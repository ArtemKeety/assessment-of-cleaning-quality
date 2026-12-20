import React from "react";
import PhotoGallery from "./PhotoGallery";
import { getReportDetails, watchReportProgress } from "../api";
import { showError } from "../ui/alerts";

class ReportDetails extends React.Component {
    constructor(props) {
        super(props);
        this.state = {
            details: [],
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

    componentDidUpdate(prevProps) {
        if (this.props.id !== prevProps.id || this.props.session !== prevProps.session) {
            if (this.abortController) {
                this.abortController.abort();
                this.abortController = null;
            }

            if (this.props.session) {
                this.setState(
                    { details: [], progress: 0 },
                    () => this.watchProgressThenLoadDetails(this.props.session)
                );
            }
        }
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
        return getReportDetails(this.props.id, token)
            .then((res) => {
                if (!this._isMounted) return;
                this.setState({ details: res.data || [] });
            })
            .catch((error) => {
                showError(error);
            });
    };

    watchProgressThenLoadDetails = async (token) => {
        this.setState({ isLoadingReport: true, progress: 0 });

        if (this.abortController) {
            this.abortController.abort();
            this.abortController = null;
        }
        this.abortController = new AbortController();

        try {
            await watchReportProgress(this.props.id, token, {
                signal: this.abortController.signal,
                onProgress: (progress) => {
                    if (this._isMounted) this.setState({ progress });
                },
            });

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
        const { details, isLoadingReport, progress } = this.state;

        return (
            <PhotoGallery
                title="Детали отчёта"
                onClose={this.handleClose}
                details={details}
                isLoading={isLoadingReport}
                emptyText="Нет данных по этому отчёту."
                folder="report"
                mainAlt="Основное фото отчёта"
                showInfo
                headerExtra={
                    isLoadingReport ? (
                        <div className="progress-block">
                            <div className="progress-label">Формируем отчёт… {progress}%</div>
                            <div className="progress-track">
                                <div className="progress-fill" style={{ width: `${progress}%` }} />
                            </div>
                            <div className="progress-hint">
                                Можно закрыть окно и продолжать работу — отчёт догрузится позже.
                            </div>
                        </div>
                    ) : null
                }
            />
        );
    }
}

export default ReportDetails;
