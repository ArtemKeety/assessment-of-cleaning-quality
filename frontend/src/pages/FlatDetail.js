import React from "react";
import "../css/flatDetails.css";
import axios from "axios";
import Swal from "sweetalert2";

const BaseUrl = process.env.REACT_APP_BASE_URL;

class FlatDetails extends React.Component {
    constructor(props) {
        super(props);
        this.state = {
            session: this.props.session,
            flat_id: this.props.id,
            details: [],
            selectedIndex: 0, // индекс выбранной фотки
        };
    }

    componentDidMount() {
        if (this.props.session) {
            this.fetchFlatDetails(this.props.session);
        }
    }

    handleClose = () => {
        const { navigate } = this.props;
        if (typeof navigate === "function") {
            navigate("/flats");
        }
    };

    fetchFlatDetails = (token) => {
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
                });
            })
            .catch((error) => {
                Swal.fire({ title: "Ошибка", text: error.response?.data?.message || error.message, icon: "error" });
            })
    };

    buildPhotoUrl = (path) => {
        if (!path) return null;
        return `${BaseUrl.replace(/\/$/, "")}/static/flat/${String(path).replace(/^\//, "")}`;
    };

    handleThumbnailClick = (index) => {
        this.setState({ selectedIndex: index });
    };

    render() {
        const { details, selectedIndex, isLoad } = this.state;

        const hasDetails = details && details.length > 0;
        const mainDetail = hasDetails ? (details[selectedIndex] || details[0]) : null;
        const mainPhotoUrl = mainDetail ? this.buildPhotoUrl(mainDetail.path) : null;

        return (
            <>
                <div className="flatdetails-overlay">
                    <div className="flatdetails-modal">
                        <div className="flatdetails-header">
                            <h2 className="flatdetails-title">Детали квартиры</h2>
                            <button
                                type="button"
                                className="flatdetails-close"
                                onClick={this.handleClose}
                                disabled={isLoad}
                                style={isLoad ? { opacity: 0.6, cursor: "not-allowed" } : undefined}
                            >
                                ×
                            </button>
                        </div>

                        <div className="flatdetails-body">
                            {/* Если данных нет */}
                            {!hasDetails && !isLoad && <p>Фотографии не найдены.</p>}
                            {!hasDetails && isLoad && <p>Загрузка…</p>}

                            {/* Если данные есть */}
                            {hasDetails && (
                                <>
                                    {mainPhotoUrl && (
                                        <div className="flatdetails-main-photo">
                                            <img
                                                key={mainPhotoUrl}
                                                src={mainPhotoUrl}
                                                alt={mainDetail.id || "Основное фото"}
                                                className="flatdetails-main-photo-img"
                                            />
                                        </div>
                                    )}

                                    {details.length > 1 && (
                                        <div className="flatdetails-thumbnails">
                                            {details.map((detail, index) => {
                                                const thumbUrl = this.buildPhotoUrl(detail.path);
                                                if (!thumbUrl) return null;
                                                const isActive = index === selectedIndex;

                                                return (
                                                    <div
                                                        key={detail.id || index}
                                                        className={
                                                            "flatdetails-thumb" +
                                                            (isActive ? " flatdetails-thumb--active" : "")
                                                        }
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
            </>
        );
    }
}

export default FlatDetails;
