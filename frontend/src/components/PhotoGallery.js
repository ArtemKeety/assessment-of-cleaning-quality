import React from "react";
import { photoUrl } from "../api";
import ModalPortal from "./ModalPortal";
import "../css/flatDetails.css";

class PhotoGallery extends React.Component {
    constructor(props) {
        super(props);
        this.state = { selectedIndex: 0 };
    }

    componentDidUpdate(prevProps) {
        if (prevProps.details !== this.props.details) {
            this.setState({ selectedIndex: 0 });
            this.preload(this.props.details, this.props.folder);
        }
    }

    componentDidMount() {
        this.preload(this.props.details, this.props.folder);
    }

    preload = (details, folder) => {
        (details || []).forEach((item) => {
            const url = photoUrl(folder, item?.path);
            if (!url) return;
            const img = new Image();
            img.src = url;
        });
    };

    handleThumbnailClick = (e, index) => {
        e.preventDefault();
        e.stopPropagation();
        this.setState({ selectedIndex: index });
    };

    render() {
        const {
            title,
            onClose,
            details,
            isLoading,
            emptyText,
            folder,
            mainAlt,
            showInfo,
            headerExtra,
        } = this.props;
        const { selectedIndex } = this.state;

        const hasDetails = details && details.length > 0;
        const mainDetail = hasDetails ? details[selectedIndex] || details[0] : null;
        const mainPhotoUrl = mainDetail ? photoUrl(folder, mainDetail.path) : null;

        return (
            <ModalPortal sheetClassName="modal-sheet--viewer">
                <div className="flatdetails-header">
                    <h2 className="flatdetails-title">{title}</h2>
                    <button
                        type="button"
                        className="flatdetails-close"
                        onClick={onClose}
                        aria-label="Закрыть"
                    >
                        ×
                    </button>
                </div>

                {headerExtra}

                <div
                    className={
                        "flatdetails-body" +
                        (hasDetails || isLoading ? " flatdetails-body--gallery" : "")
                    }
                >
                    {!hasDetails && !isLoading && <p>{emptyText}</p>}

                    {!hasDetails && isLoading && (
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
                                {showInfo && (
                                    <div className="detail-info detail-info--skeleton">
                                        <div className="skeleton skeleton--line skeleton--line-lg" />
                                        <div className="skeleton skeleton--line" />
                                        <div className="skeleton skeleton--line skeleton--line-sm" />
                                    </div>
                                )}
                            </div>
                        </>
                    )}

                    {hasDetails && details.length > 1 && (
                        <div className="flatdetails-thumbnails" role="tablist" aria-label="Фотографии">
                            {details.map((detail, index) => {
                                const thumbUrl = photoUrl(folder, detail.path);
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
                                        alt={mainDetail.id || mainAlt}
                                        className="flatdetails-main-photo-img"
                                        draggable={false}
                                    />
                                )}
                            </div>

                            {showInfo && (
                                <div className="detail-info">
                                    <strong>Описание:</strong> {mainDetail.info || "—"}
                                </div>
                            )}
                        </div>
                    )}
                </div>
            </ModalPortal>
        );
    }
}

export default PhotoGallery;
