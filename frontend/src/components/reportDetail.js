import React from "react";
import "../css/flatDetails.css";
import axios from "axios";
import Swal from "sweetalert2";

const BaseUrl = process.env.REACT_APP_BASE_URL;

class ReportDetails extends React.Component {
    constructor(props) {
        super(props);
        this.state = {
            session: this.props.session,
            report_id: this.props.id,
            details: [],
            selectedIndex: 0,

            // прогресс внутри модалки (НЕ блокирует сайт)
            isLoadingReport: false,
            progress: 0,
        };

        this.abortController = null;
        this._isMounted = false;
    }

    componentDidMount() {
        this._isMounted = true;

        const token = this.props.session;
        if (!token) return;

        // Сначала смотрим прогресс. Когда будет 100 — заберём из БД
        this.watchProgressThenLoadDetails(token);
    }

    componentWillUnmount() {
        this._isMounted = false;

        if (this.abortController) {
            this.abortController.abort();
            this.abortController = null;
        }
    }

    handleClose = () => {
        // пользователь может закрыть модалку и гулять по сайту
        if (this.abortController) {
            this.abortController.abort();
            this.abortController = null;
        }

        const { navigate, onClose } = this.props;

        if (typeof onClose === "function") {
            onClose();
            return;
        }

        if (typeof navigate === "function") {
            navigate("/reports");
        }
    };

    fetchReportDetails = (token) => {
        return axios
            .get(`${BaseUrl}/report/api/v1/${this.state.report_id}`, {
                headers: { Authorization: `Bearer ${token}` },
            })
            .then((res) => {
                const details = res.data || [];
                if (!this._isMounted) return;
                this.setState({ details, selectedIndex: 0 });
            })
            .catch((error) => {
                Swal.fire({ text: error.response?.data?.message || error.message, icon: "error" });
            });
    };

    buildPhotoUrl = (path) => {
        if (!path) return null;
        return `${BaseUrl.replace(/\/$/, "")}/static/report/${String(path).replace(/^\//, "")}`;
    };

    handleThumbnailClick = (index) => {
        this.setState({ selectedIndex: index });
    };


    watchProgressThenLoadDetails = async (token) => {
        const reportId = this.state.report_id;

        this.setState({ isLoadingReport: true, progress: 0 });

        if (this.abortController) {
            this.abortController.abort();
            this.abortController = null;
        }
        this.abortController = new AbortController();

        try {
            const resp = await fetch(`${BaseUrl}/report/api/v1/task/${reportId}`, {
                method: "GET",
                headers: {
                    Authorization: `Bearer ${token}`,
                    Accept: "text/event-stream",
                },
                signal: this.abortController.signal,
            });

            if (!resp.ok || !resp.body) {
                if (!this._isMounted) return;
                this.setState({ isLoadingReport: false });
                await this.fetchReportDetails(token);
                return;
            }

            const reader = resp.body.getReader();
            const decoder = new TextDecoder("utf-8");

            let buffer = "";
            let gotEnd = false;

            while (true) {
                const { value, done } = await reader.read();
                if (done) break;

                buffer += decoder.decode(value, { stream: true });

                // ✅ читаем построчно
                let nlIndex;
                while ((nlIndex = buffer.indexOf("\n")) !== -1) {
                    const line = buffer.slice(0, nlIndex).trim();
                    buffer = buffer.slice(nlIndex + 1);

                    if (!line) continue;

                    // ✅ только end завершает процесс
                    if (line.toLowerCase() === "end") {
                        gotEnd = true;
                        break;
                    }

                    // числа обновляют прогресс; 100 само по себе ещё не конец — ждём end
                    const num = Number(line);
                    if (!Number.isNaN(num)) {
                        const p = Math.max(0, Math.min(100, num));
                        if (this._isMounted) this.setState({ progress: p });
                    }
                }

                if (gotEnd) break;

                // защита от разрастания буфера
                if (buffer.length > 2000) buffer = buffer.slice(-2000);
            }

            if (!this._isMounted) return;

            // ✅ end получен (или поток завершился) -> закрываем и идём в БД
            this.setState({ isLoadingReport: false });
            await this.fetchReportDetails(token);
        } catch (e) {
            if (e?.name === "AbortError") return;
            if (!this._isMounted) return;

            this.setState({ isLoadingReport: false });
            await this.fetchReportDetails(token);
        } finally {
            this.abortController = null;
        }
    };


    render() {
        const { details, selectedIndex, isLoadingReport, progress } = this.state;

        const hasDetails = details && details.length > 0;
        const mainDetail = hasDetails ? details[selectedIndex] || details[0] : null;
        const mainPhotoUrl = mainDetail ? this.buildPhotoUrl(mainDetail.path) : null;

        return (
            <div className="flatdetails-overlay">
                <div className="flatdetails-modal">
                    <div className="flatdetails-header">
                        <h2 className="flatdetails-title">Детали отчёта</h2>
                        <button type="button" className="flatdetails-close" onClick={this.handleClose}>
                            ×
                        </button>
                    </div>

                    {/* Индикатор прогресса внутри модалки (не блокирует сайт) */}
                    {isLoadingReport && (
                        <div style={{ margin: "0 0 12px 0" }}>
                            <div style={{ fontSize: 14, marginBottom: 6 }}>Формируем отчёт… {progress}%</div>
                            <div style={{ height: 8, background: "#eee", borderRadius: 6, overflow: "hidden" }}>
                                <div style={{ height: "100%", width: `${progress}%`, background: "#4caf50" }} />
                            </div>
                            <div style={{ fontSize: 12, marginTop: 6, opacity: 0.7 }}>
                                Можно закрыть окно и продолжать работу — отчёт догрузится позже.
                            </div>
                        </div>
                    )}

                    <div className="flatdetails-body">
                        {!hasDetails && !isLoadingReport && <p>Нет данных по этому отчёту.</p>}
                        {!hasDetails && isLoadingReport && <p>Отчёт ещё готовится…</p>}

                        {hasDetails && (
                            <>
                                {mainPhotoUrl && (
                                    <div className="flatdetails-main-photo">
                                        <img
                                            key={mainPhotoUrl}
                                            src={mainPhotoUrl}
                                            alt={mainDetail.id || "Основное фото отчёта"}
                                            className="flatdetails-main-photo-img"
                                        />
                                    </div>
                                )}

                                <div className="reportdetail-info-text" style={{ marginBottom: "12px" }}>
                                    <strong>Описание:</strong> {mainDetail.info || "—"}
                                </div>

                                {details.length > 1 && (
                                    <div className="flatdetails-thumbnails">
                                        {details.map((detail, index) => {
                                            const thumbUrl = this.buildPhotoUrl(detail.path);
                                            if (!thumbUrl) return null;
                                            const isActive = index === selectedIndex;

                                            return (
                                                <div
                                                    key={detail.id || index}
                                                    className={"flatdetails-thumb" + (isActive ? " flatdetails-thumb--active" : "")}
                                                    onClick={() => this.handleThumbnailClick(index)}
                                                >
                                                    <img
                                                        src={thumbUrl}
                                                        alt={detail.id || `Фото ${index + 1}`}
                                                        className="flatdetails-thumb-img"
                                                    />
                                                </div>
                                            );
                                        })}
                                    </div>
                                )}
                            </>
                        )}
                    </div>
                </div>
            </div>
        );
    }
}

export default ReportDetails;
