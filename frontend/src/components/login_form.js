import React from "react";
import AuthField from "./AuthField";
import { showWarning } from "../ui/alerts";

class LoginForm extends React.Component {
    constructor(props) {
        super(props);
        this.state = {
            login: "",
            password: "",
        };
    }

    handlerSubmit = (e) => {
        if (e) e.preventDefault();
        const { func } = this.props;
        const { login, password } = this.state;

        if (!login.trim()) {
            showWarning("Нет логина");
            return;
        }

        if (password.length < 3) {
            showWarning("Нет пароля");
            return;
        }

        if (password.length > 100) {
            showWarning("Пароль слишком большой");
            return;
        }

        if (login.length > 100) {
            showWarning("Логин слишком большой");
            return;
        }

        func({ login: login, password: password });
    };

    render() {
        return (
            <form className="login" onSubmit={this.handlerSubmit}>
                <AuthField
                    id="auth-login"
                    label="Логин"
                    type="text"
                    autoComplete="username"
                    placeholder="Введите имя пользователя"
                    value={this.state.login}
                    onChange={(e) => this.setState({ login: e.target.value })}
                />
                <AuthField
                    id="auth-password"
                    label="Пароль"
                    type="password"
                    autoComplete="current-password"
                    placeholder="Введите пароль"
                    value={this.state.password}
                    onChange={(e) => this.setState({ password: e.target.value })}
                />
                <button type="submit" className="login-submit">
                    Войти
                </button>
            </form>
        );
    }
}

export default LoginForm;
