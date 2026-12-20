import React from "react";
import SmartImage from "./static_image";
import Button from "./button";
import { IoInformationCircleOutline } from "react-icons/io5";

function MediaCard({
    className,
    previewUrl,
    previewAlt,
    onDetail,
    children,
    extraActions,
}) {
    return (
        <div className={className}>
            {previewUrl ? (
                <div className="flat-photos">
                    <div className="flat-photo-item">
                        <SmartImage
                            src={previewUrl}
                            alt={previewAlt}
                            className="custom-image"
                        />
                    </div>
                </div>
            ) : (
                <div className="flat-no-preview">Нет превью</div>
            )}

            {children}

            <div className="flat-actions">
                <Button
                    className="flat-btn"
                    buttonName="Детали"
                    func={onDetail}
                    icon={<IoInformationCircleOutline />}
                />
                {extraActions}
            </div>
        </div>
    );
}

export default MediaCard;
