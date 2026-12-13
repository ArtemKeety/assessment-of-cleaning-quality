import React from "react";
import "../css/flatDetails.css";
import axios from "axios";
import Swal from "sweetalert2";
import ModalPortal from "../components/ModalPortal";

const BaseUrl = process.env.REACT_APP_BASE_URL;

class FlatDetails extends React.Component {
    constructor(props) {
        super(props);
        this.state = {
            session: this.props.session,
            flat_id: this.props.id,
            details: [],
            selectedIndex: 0,
            isLoad: false,
        };
    }

    componentDidMount() {
        if (this.props.session) {
            this.fetchFlatDetails(this.props.session);
        }
    }

    componentDidUpdate(prevProps) {
        if (this.props.id !== prevProps.id || this.props.session !== prevProps.session) {
            if (this.props.session) {
                this.setState({ flat_id: this.props.id, selectedIndex: 0, details: [] }, () => {
                    this.fetchFlatDetails(this.props.session);
                });
            }
        }
    }

    handleClose = () => {
        const { navigate } = this.props;
        if (typeof navigate === "function") {
            navigate("/flats");
        }
    };

    fetchFlatDetails = (token) => {
        this.setState({ isLoad: true });
        axios
            .get(`${BaseUrl}/flat/api/v1/${this.state.flat_id}`, {
                headers: {
                    Authorization: `Bearer ${token}`,
                },
            })
            .then((res) => {
                const details = res.data || [];
                this.setState({
                    details,
                    selectedIndex: 0,
                    isLoad: false,
                });
                details.forEach((d) => {
                    const url = this.buildPhotoUrl(d?.path);
                    if (!url) return;
                    const img = new Image();
                    img.src = url;
                });
            })
            .catch((error) => {
                this.setState({ isLoad: false });
                Swal.fire({
                    title: "Ошибка",
                    text: error.response?.data?.message || error.message,
                    icon: "error",
                });
            });
    };

    buildPhotoUrl = (path) => {
        if (!path) return null;
        return `${BaseUrl.replace(/\/$/, "")}/static/flat/${String(path).replace(/^\//, "")}`;
    };

    handleThumbnailClick = (e, index) => {
        e.preventDefault();
        e.stopPropagation();
        this.setState({ selectedIndex: index });
    };

    render() {
        const { details, selectedIndex, isLoad } = this.state;

        const hasDetails = details && details.length > 0;
        const mainDetail = hasDetails ? details[selectedIndex] || details[0] : null;
        const mainPhotoUrl = mainDetail ? this.buildPhotoUrl(mainDetail.path) : null;

        return (
            <ModalPortal sheetClassName="modal-sheet--viewer">
                <div className="flatdetails-header">
                    <h2 className="flatdetails-title">Детали квартиры</h2>
                    <button
                        type="button"
                        className="flatdetails-close"
                        onClick={this.handleClose}
                        aria-label="Закрыть"
                    >
                        ×
                    </button>
                </div>

                <div
                    className={
                        "flatdetails-body" +
                        (hasDetails || isLoad ? " flatdetails-body--gallery" : "")
                    }
                >
                    {!hasDetails && !isLoad && <p>Фотографии не найдены.</p>}

                    {!hasDetails && isLoad && (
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
                                        alt={mainDetail.id || "Основное фото"}
                                        className="flatdetails-main-photo-img"
                                        draggable={false}
                                    />
                                )}
                            </div>
                        </div>
                    )}
                </div>
            </ModalPortal>
        );
    }
}

export default FlatDetails;
