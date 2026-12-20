import React from "react";
import MediaCard from "./MediaCard";
import { photoUrl } from "../api";

class Report extends React.Component {
    render() {
        const { onDetail } = this.props;
        const p = this.props.report || {};
        const preview = photoUrl("raw_report", p.preview);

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
            <MediaCard
                className="report-card"
                previewUrl={preview}
                previewAlt={p.name || `Отчёт #${p.id}` || "preview"}
                onDetail={onDetail}
            >
                <div className="report-info">
                    <p><strong>Дата:</strong> {formattedDate || "—"}</p>
                </div>
            </MediaCard>
        );
    }
}

export default Report;
