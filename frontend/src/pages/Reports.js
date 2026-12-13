import React from "react";
import axios from "axios";
import Report from "../components/report";
import "../css/reports.css";
import "../css/loaderFull.css";

const BaseUrl = process.env.REACT_APP_BASE_URL;

class Reports extends React.Component {
    constructor(props) {
        super(props);

        const token = props.session || "";

        this.state = {
            session: token || "",
            reports: [],
            dateFrom: "",
            dateTo: "",
        };
    }

    componentDidMount() {
        if (this.props.session) {
            this.fetchReports(this.props.session);
        }
    }

    componentDidUpdate(prevProps) {
        if (this.props.session && this.props.session !== prevProps.session) {
            this.fetchReports(this.props.session);
        }
    }

    fetchReports = (token) => {
        axios
            .get(`${BaseUrl}/report/api/v1/all`, {
                headers: { Authorization: `Bearer ${token}` },
            })
            .then((res) => {
                this.setState({ reports: res.data || [] });
            })
            .catch((error) => {
                console.error("Ошибка при получении отчётов:", error);
            });
    };

    getFilteredReports = () => {
        const { reports, dateFrom, dateTo } = this.state;

        const from = dateFrom ? new Date(`${dateFrom}T00:00:00`) : null;
        const to = dateTo ? new Date(`${dateTo}T23:59:59`) : null;

        const filtered = (reports || []).filter((r) => {
            if (!r?.date) return false;
            const d = new Date(r.date);

            if (from && d < from) return false;
            if (to && d > to) return false;
            return true;
        });

        // сначала новые
        filtered.sort((a, b) => new Date(b.date) - new Date(a.date));
        return filtered;
    };

    render() {
        const { dateFrom, dateTo } = this.state;
        const { session } = this.props
        const filtered = this.getFilteredReports();

        return (
            <div className="reports-page">
                <div className="page-header">
                    <div className="page-header-text">
                        <h1 className="page-title">Отчёты</h1>
                        <p className="page-subtitle">
                            Результаты проверки качества уборки
                        </p>
                    </div>
                </div>

                <div className="reports-filters-bar">
                    <div className="reports-filters-grid">
                        <div className="reports-filter-item">
                            <label className="reports-filter-label">С</label>
                            <input
                                className="reports-filter-input"
                                type="date"
                                value={dateFrom}
                                onChange={(e) => this.setState({ dateFrom: e.target.value })}
                            />
                        </div>

                        <div className="reports-filter-item">
                            <label className="reports-filter-label">По</label>
                            <input
                                className="reports-filter-input"
                                type="date"
                                value={dateTo}
                                onChange={(e) => this.setState({ dateTo: e.target.value })}
                            />
                        </div>
                    </div>

                    <button
                        type="button"
                        className="reports-filter-reset"
                        onClick={() => this.setState({ dateFrom: "", dateTo: "" })}
                        disabled={!dateFrom && !dateTo}
                    >
                        Сбросить фильтр
                    </button>
                </div>

                <div className="reports-list">
                    {filtered.length === 0 && (
                        <div className="empty-state">
                            Отчётов за выбранный период нет.
                        </div>
                    )}

                    {filtered.map((report) => (
                        <Report key={report.id} report={report} session={session} />
                    ))}
                </div>
            </div>
        );
    }
}

export default Reports;
