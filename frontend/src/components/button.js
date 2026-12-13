import React from "react";
import PropTypes from "prop-types";
import { IoCloseCircleSharp } from "react-icons/io5";
import { useNavigate } from "react-router-dom";
import "../css/button.css";

class Button extends React.Component {
    static defaultProps = {
        buttonName: "Кнопка",
        icon: <IoCloseCircleSharp className="delete-icon" />,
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

Button.propTypes = {
    buttonName: PropTypes.string,
    icon: PropTypes.node,
    func: PropTypes.func,
    to: PropTypes.string,
    className: PropTypes.string,
    navigate: PropTypes.func,
};

export default withNavigate(Button);
