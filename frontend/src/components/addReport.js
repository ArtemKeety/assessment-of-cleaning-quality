import axios from "axios";
import React from "react";
import Swal from "sweetalert2";
import "../css/addReport.css";
import ModalPortal from "./ModalPortal";

const BaseUrl = process.env.REACT_APP_BASE_URL;

class AddReport extends React.Component {
    constructor(props) {
        super(props);
        this.state = {
            session: this.props.session,
            flat_id: this.props.id,
            details: [],
            reportPhotos: {}, // { [detailId]: { file, preview } | null }
            resetCounter: 0,
        };
    }

    componentDidMount() {
        if (this.props.session) {
            this.fetchFlatDetails(this.props.session);
        }
    }

    componentWillUnmount() {
        Object.values(this.state.reportPhotos).forEach((v) => {
            if (v?.preview) URL.revokeObjectURL(v.preview);
        });
    }

    fetchFlatDetails = (token) => {
        axios.get(`${BaseUrl}/flat/api/v1/${this.state.flat_id}`, {
            headers: { Authorization: `Bearer ${token}` },
        })
            .then((res) => {
                const details = res.data || [];
                this.setState({ details });

                this.setState((prev) => {
                    const next = { ...prev.reportPhotos };
                    details.forEach((d) => {
                        if (next[d.id] === undefined) next[d.id] = null;
                    });
                    return { reportPhotos: next };
                });
            })
            .catch((error) => {
                Swal.fire(error.response?.data?.message || error.message);
            });
    };

    buildPhotoUrl = (path) => {
        if (!path) return null;
        return `${BaseUrl.replace(/\/$/, "")}/static/flat/${String(path).replace(/^\//, "")}`;
    };

    areAllPhotosFilled = () => {
        const { details, reportPhotos } = this.state;

        if (!details || details.length === 0) return false;

        return details.every((d) => {
            const v = reportPhotos?.[d.id];
            return v && v.file;
        });
    };


    handleAddClick = () => {
        Swal.fire({
            text: "Вы уверены, что хотите создать отчёт?",
            icon: "question",
            showCancelButton: true,
            confirmButtonColor: "#4cd630ff",
            cancelButtonColor: "#d33",
            confirmButtonText: "Да, создать",
            cancelButtonText: "Отмена",
        }).then((result) => {
            if (result.isConfirmed) this.handleCreateReport();
        });
    };

    handleFileUpload = (detailId, file) => {
        this.setState((prev) => {
            const old = prev.reportPhotos[detailId];
            if (old?.preview) URL.revokeObjectURL(old.preview);

            if (!file) {
                return { reportPhotos: { ...prev.reportPhotos, [detailId]: null } };
            }

            const preview = URL.createObjectURL(file);
            return { reportPhotos: { ...prev.reportPhotos, [detailId]: { file, preview } } };
        });
    };

    handleCreateReport = () => {
        const { flat_id, reportPhotos, details } = this.state;
        const { onClose, session } = this.props;

        const files = Object.values(reportPhotos)
            .map((v) => v?.file)
            .filter(Boolean);

        if (!flat_id) {
            Swal.fire("Ошибка", "Не указан ID квартиры.", "error");
            return;
        }

        if (files.length === 0) {
            Swal.fire("Внимание", "Выберите фотографии.", "warning");
            return;
        }

        const missing = details.filter((d) => !reportPhotos?.[d.id]?.file);
        if (missing.length > 0) {
            Swal.fire(
                "Внимание",
                `Заполните фотографии для всех позиций (${missing.length} не хватает).`,
                "warning"
            );
            return;
        }

        const formData = new FormData();
        formData.append("flat_id", flat_id);
        files.forEach((file) => formData.append("photos", file));

        axios
            .post(`${BaseUrl}/report/api/v1/add`, formData, {
                headers: { Authorization: `Bearer ${session}` },
            })
            .then(async (res) => {
                await Swal.fire("Успех", "Отчёт успешно создан.", "success");
                Object.values(this.state.reportPhotos).forEach((v) => {
                    if (v?.preview) URL.revokeObjectURL(v.preview);
                });

                this.setState((prev) => ({
                    reportPhotos: {},
                    resetCounter: prev.resetCounter + 1,
                }));

                onClose?.();
            })
            .catch((error) => {
                console.error(error);
                Swal.fire({ title: "Ошибка", text: error.response?.data?.message || error.message, icon: "error" });
            });
    };

    render() {
        const { onClose } = this.props;
        const { details, resetCounter, reportPhotos } = this.state;

        return (
            <ModalPortal wide>
                <div className="flatdetails-header">
                    <h2 className="flatdetails-title">Отчёт по квартире</h2>
                    <button
                        type="button"
                        className="flatdetails-close"
                        onClick={onClose}
                        aria-label="Закрыть"
                    >
                        ×
                    </button>
                </div>

                <div className="flatdetails-body report-body">
                    <div className="report-scroll">
                        <div className="report-details-list">
                            {details.length === 0 && (
                                <p className="report-details-empty">Фотографий пока нет.</p>
                            )}

                            {details.map((detail) => {
                                const url = this.buildPhotoUrl(detail.path);
                                const uploaded = reportPhotos[detail.id];

                                return (
                                    <div key={detail.id} className="report-detail-row report-compare-row">
                                        <div className="report-compare-col">
                                            <div className="report-compare-label">Эталон</div>
                                            <div className="report-photo-frame">
                                                {url ? (
                                                    <img
                                                        src={url}
                                                        alt={detail.id || "photo"}
                                                        className="report-detail-image"
                                                        draggable={false}
                                                    />
                                                ) : (
                                                    <div className="report-detail-noimage">Нет фото</div>
                                                )}
                                            </div>
                                        </div>

                                        <div className="report-compare-col">
                                            <div className="report-compare-label">После уборки</div>
                                            <div className="report-photo-frame">
                                                {uploaded ? (
                                                    <div className="report-upload-preview-wrap">
                                                        <img
                                                            src={uploaded.preview}
                                                            alt="uploaded"
                                                            className="report-upload-preview"
                                                            draggable={false}
                                                        />
                                                        <button
                                                            type="button"
                                                            className="report-upload-remove-x"
                                                            onClick={() => this.handleFileUpload(detail.id, null)}
                                                            title="Удалить"
                                                            aria-label="Удалить"
                                                        >
                                                            ×
                                                        </button>
                                                    </div>
                                                ) : (
                                                    <label
                                                        className="report-upload-dropzone"
                                                        key={`${detail.id}-${resetCounter}`}
                                                    >
                                                        <span className="report-upload-text">
                                                            Нажмите для загрузки фото
                                                        </span>
                                                        <span className="report-upload-hint">
                                                            JPG, PNG — одно фото на позицию
                                                        </span>
                                                        <input
                                                            type="file"
                                                            accept="image/*"
                                                            className="report-upload-input-hidden"
                                                            onChange={(e) => {
                                                                const file = e.target.files?.[0];
                                                                if (file) this.handleFileUpload(detail.id, file);
                                                                e.target.value = "";
                                                            }}
                                                        />
                                                    </label>
                                                )}
                                            </div>
                                        </div>
                                    </div>
                                );
                            })}
                        </div>
                    </div>

                    <div className="report-footer">
                        <button
                            type="button"
                            className="report-submit-btn"
                            onClick={this.handleAddClick}
                        >
                            Создать отчёт
                        </button>
                    </div>
                </div>
            </ModalPortal>
        );
    }
}

export default AddReport;
