import React from "react";
import { useNavigate } from "react-router-dom";
import "../css/button.css";

class Button extends React.Component {
    static defaultProps = {
        buttonName: "Кнопка",
        func: () => { },
        to: null,
    };

    handleClick = () => {
        const { to, func, navigate } = this.props;
        if (to && navigate) {
            navigate(to);
        } else {
            func();
        }
    };

    render() {
        const { buttonName, icon, className } = this.props;

        return (
            <button className={["button", className].filter(Boolean).join(" ")} type="button" onClick={this.handleClick}>
                <span className="icon">{icon}</span>
                <span className="button-text">{buttonName}</span>
            </button>
        );
    }
}

function withNavigate(Component) {
    return function (props) {
        const navigate = useNavigate();
        return <Component {...props} navigate={navigate} />;
    };
}

export default withNavigate(Button);
