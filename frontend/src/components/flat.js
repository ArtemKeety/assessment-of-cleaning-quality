import React from "react";
import SmartImage from "./static_image";
import "../css/flat.css";
import Button from "./button";
import { IoInformationCircleOutline } from "react-icons/io5";
import { FaRegFileAlt } from "react-icons/fa";
import AddReport from "./addReport"

const BaseUrl = process.env.REACT_APP_BASE_URL;

class Flat extends React.Component {
    constructor(props) {
        super(props);
        this.state = {
            showReport: false,
            session: this.props.session,
        };
    }

    handleOpenReport = () => {
        this.setState({ showReport: true });
    };

    handleCloseReport = () => {
        this.setState({ showReport: false });
    };

    render() {
        const p = this.props.flat || {};
        const preview = p.preview
            ? `${BaseUrl.replace(/\/$/, "")}/static/flat/${String(p.preview).replace(/^\//, "")}`
            : null;

        const { onDetail } = this.props;
        const { showReport } = this.state;

        return (
            <div className="flat-card">
                {preview ? (
                    <div className="flat-photos">
                        <div className="flat-photo-item">
                            <SmartImage
                                src={preview}
                                alt={p.name || "preview"}
                                className="custom-image"
                            />
                        </div>
                    </div>
                ) : (
                    <div className="flat-no-preview">Нет превью</div>
                )}

                <h1 title={p.name}>{p.name}</h1>

                <div className="flat-actions">
                    <Button
                        className="flat-btn"
                        buttonName="Детали"
                        func={onDetail}
                        icon={<IoInformationCircleOutline />}
                    />

                    <Button
                        className="flat-btn"
                        buttonName="Отчёт"
                        func={this.handleOpenReport}
                        icon={<FaRegFileAlt />}
                    />
                </div>

                {showReport && (
                    <AddReport
                        id={p.id}
                        session={this.props.session}
                        onClose={this.handleCloseReport}
                    />
                )}
            </div>
        );
    }
}

export default Flat;
