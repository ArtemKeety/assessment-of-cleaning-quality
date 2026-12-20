import React from "react";
import "../css/flat.css";
import Button from "./button";
import { FaRegFileAlt } from "react-icons/fa";
import AddReport from "./addReport";
import MediaCard from "./MediaCard";
import { photoUrl } from "../api";

class Flat extends React.Component {
    constructor(props) {
        super(props);
        this.state = {
            showReport: false,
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
        const preview = photoUrl("flat", p.preview);
        const { onDetail } = this.props;
        const { showReport } = this.state;

        return (
            <>
                <MediaCard
                    className="flat-card"
                    previewUrl={preview}
                    previewAlt={p.name || "preview"}
                    onDetail={onDetail}
                    extraActions={
                        <Button
                            className="flat-btn"
                            buttonName="Отчёт"
                            func={this.handleOpenReport}
                            icon={<FaRegFileAlt />}
                        />
                    }
                >
                    <h1 title={p.name}>{p.name}</h1>
                </MediaCard>

                {showReport && (
                    <AddReport
                        id={p.id}
                        session={this.props.session}
                        navigate={this.props.navigate}
                        onClose={this.handleCloseReport}
                    />
                )}
            </>
        );
    }
}

export default Flat;
