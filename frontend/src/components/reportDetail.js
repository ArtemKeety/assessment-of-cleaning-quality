import React from "react";
import "../css/flatDetails.css";
import axios from "axios";
import Swal from "sweetalert2";
import ModalPortal from "./ModalPortal";

const BaseUrl = process.env.REACT_APP_BASE_URL;

class ReportDetails extends React.Component {
    constructor(props) {
        super(props);
        this.state = {
            session: this.props.session,
            report_id: this.props.id,
            details: [],
            selectedIndex: 0,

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
                details.forEach((d) => {
                    const url = this.buildPhotoUrl(d?.path);
                    if (!url) return;
                    const img = new Image();
                    img.src = url;
                });
            })
            .catch((error) => {
                Swal.fire({ text: error.response?.data?.message || error.message, icon: "error" });
            });
    };

    buildPhotoUrl = (path) => {
        if (!path) return null;
        return `${BaseUrl.replace(/\/$/, "")}/static/report/${String(path).replace(/^\//, "")}`;
    };

    handleThumbnailClick = (e, index) => {
        e.preventDefault();
        e.stopPropagation();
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

                let nlIndex;
                while ((nlIndex = buffer.indexOf("\n")) !== -1) {
                    const line = buffer.slice(0, nlIndex).trim();
                    buffer = buffer.slice(nlIndex + 1);

                    if (!line) continue;

                    if (line.toLowerCase() === "end") {
                        gotEnd = true;
                        break;
                    }

                    const num = Number(line);
                    if (!Number.isNaN(num)) {
                        const p = Math.max(0, Math.min(100, num));
                        if (this._isMounted) this.setState({ progress: p });
                    }
                }

                if (gotEnd) break;

                if (buffer.length > 2000) buffer = buffer.slice(-2000);
            }

            if (!this._isMounted) return;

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
            <ModalPortal sheetClassName="modal-sheet--viewer">
                <div className="flatdetails-header">
                    <h2 className="flatdetails-title">Детали отчёта</h2>
                    <button
                        type="button"
                        className="flatdetails-close"
                        onClick={this.handleClose}
                        aria-label="Закрыть"
                    >
                        ×
                    </button>
                </div>

                {isLoadingReport && (
                    <div className="progress-block">
                        <div className="progress-label">Формируем отчёт… {progress}%</div>
                        <div className="progress-track">
                            <div className="progress-fill" style={{ width: `${progress}%` }} />
                        </div>
                        <div className="progress-hint">
                            Можно закрыть окно и продолжать работу — отчёт догрузится позже.
                        </div>
                    </div>
                )}

                <div
                    className={
                        "flatdetails-body" +
                        (hasDetails || isLoadingReport ? " flatdetails-body--gallery" : "")
                    }
                >
                    {!hasDetails && !isLoadingReport && <p>Нет данных по этому отчёту.</p>}

                    {/* Skeleton while report is generating */}
                    {!hasDetails && isLoadingReport && (
                        <>
                            <div className="flatdetails-thumbnails" aria-hidden="true">
                                {[0, 1, 2].map((i) => (
                                    <div key={i} className="flatdetails-thumb flatdetails-thumb--skeleton">
                                        <div className="skeleton skeleton--thumb" />
                                    </div>
                                ))}
                            </div>
                            <div className="flatdetails-stage">
                                <div className="flatdetails-main-photo flatdetails-main-photo--skeleton">
                                    <div className="skeleton skeleton--photo" />
                                </div>
                                <div className="detail-info detail-info--skeleton">
                                    <div className="skeleton skeleton--line skeleton--line-lg" />
                                    <div className="skeleton skeleton--line" />
                                    <div className="skeleton skeleton--line skeleton--line-sm" />
                                </div>
                            </div>
                        </>
                    )}

                    {hasDetails && details.length > 1 && (
                        <div className="flatdetails-thumbnails" role="tablist" aria-label="Фотографии">
                            {details.map((detail, index) => {
                                const thumbUrl = this.buildPhotoUrl(detail.path);
                                if (!thumbUrl) return null;
                                const isActive = index === selectedIndex;

                                return (
                                    <button
                                        type="button"
                                        key={detail.id || index}
                                        role="tab"
                                        aria-selected={isActive}
                                        className={
                                            "flatdetails-thumb" +
                                            (isActive ? " flatdetails-thumb--active" : "")
                                        }
                                        onClick={(e) => this.handleThumbnailClick(e, index)}
                                    >
                                        <img
                                            src={thumbUrl}
                                            alt={detail.id || `Фото ${index + 1}`}
                                            className="flatdetails-thumb-img"
                                            draggable={false}
                                        />
                                    </button>
                                );
                            })}
                        </div>
                    )}

                    {hasDetails && (
                        <div className="flatdetails-stage">
                            <div className="flatdetails-main-photo">
                                {mainPhotoUrl && (
                                    <img
                                        src={mainPhotoUrl}
                                        alt={mainDetail.id || "Основное фото отчёта"}
                                        className="flatdetails-main-photo-img"
                                        draggable={false}
                                    />
                                )}
                            </div>

                            <div className="detail-info">
                                <strong>Описание:</strong> {mainDetail.info || "—"}
                            </div>
                        </div>
                    )}
                </div>
            </ModalPortal>
        );
    }
}

export default ReportDetails;
