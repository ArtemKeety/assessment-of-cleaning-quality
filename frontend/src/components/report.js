import React from "react";
import SmartImage from "./static_image";
import Button from "./button";
import { IoInformationCircleOutline } from "react-icons/io5";
import ReportDetails from "./reportDetail"; // <-- компонент модалки деталей отчёта
// поправь путь, если файл лежит иначе

const BaseUrl = process.env.REACT_APP_BASE_URL;

class Report extends React.Component {
    constructor(props) {
        super(props);
        this.state = {
            showDetails: false,
            session: this.props.session,
        };
    }

    handleReportDetail = () => {
        this.setState({ showDetails: true });
    };

    handleCloseDetails = () => {
        this.setState({ showDetails: false });
    };

    render() {
        const { showDetails, session } = this.state;
        const p = this.props.report || {};

        const preview = p.preview
            ? `${BaseUrl.replace(/\/$/, "")}/static/raw_report/${String(p.preview).replace(/^\//, "")}`
            : null;

        // форматируем дату в локальное время
        let formattedDate = "";
        if (p.date) {
            try {
                const raw = p.date.endsWith("Z") ? p.date : p.date + "Z";
                formattedDate = new Date(raw).toLocaleString();
            } catch {
                formattedDate = p.date;
            }
        }

        return (
            <div className="report-card">
                {preview ? (
                    <div className="flat-photos">
                        <div className="flat-photo-item">
                            <SmartImage
                                src={preview}
                                alt={p.name || `Отчёт #${p.id}` || "preview"}
                                className="custom-image"
                            />
                        </div>
                    </div>
                ) : (
                    <div className="flat-no-preview">Нет превью</div>
                )}

                <div className="report-info">
                    <p><strong>Дата:</strong> {formattedDate || "—"}</p>
                </div>

                <div className="flat-actions">
                    <Button
                        className="flat-btn"
                        buttonName="Детали"
                        func={this.handleReportDetail}
                        icon={<IoInformationCircleOutline />}
                    />
                </div>

                {/* Модалка с деталями отчёта */}
                {showDetails && (
                    <ReportDetails
                        id={p.id}            // id отчёта
                        session={session}
                        onClose={this.handleCloseDetails}
                    />
                )}
            </div>
        );
    }
}

export default Report;
