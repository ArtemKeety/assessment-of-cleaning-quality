import React from "react";
import Button from "./button";
import { AiTwotoneHome } from "react-icons/ai";
import { AiTwotoneFileText } from "react-icons/ai";
import { AiOutlineFormatPainter } from "react-icons/ai";
import { AiOutlineLogout } from "react-icons/ai";
import { useLocation } from "react-router-dom";
import "../css/aside.css";

class Aside extends React.Component {
    render() {
        const { out_func, location } = this.props;
        const path = location?.pathname || "";

        return (
            <aside className="aside">
                <div className="aside-top">
                    <div className="logo-section">
                        <AiOutlineFormatPainter className="icon-logo" />
                        <h2 className="app-name">Assessment of Cleaning Quality</h2>
                    </div>

                    <div className="nav-buttons">
                        <Button
                            buttonName="Квартиры"
                            icon={<AiTwotoneHome />}
                            to="/flats"
                            className={path.startsWith("/flats") ? "active" : ""}
                        />
                        <Button
                            buttonName="Отчёты"
                            icon={<AiTwotoneFileText />}
                            to="/reports"
                            className={path.startsWith("/reports") ? "active" : ""}
                        />
                    </div>
                </div>

                <div className="aside-bottom">
                    <Button
                        buttonName="Выход"
                        icon={<AiOutlineLogout />}
                        func={(data) => out_func(data)}
                        className="logout-btn"
                    />
                </div>
            </aside>
        );
    }
}

function withLocation(Component) {
    return function (props) {
        const location = useLocation();
        return <Component {...props} location={location} />;
    };
}

export default withLocation(Aside);
