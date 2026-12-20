import React from "react";
import AuthField from "./AuthField";
import { showWarning } from "../ui/alerts";

class RegForm extends React.Component {
    constructor(props) {
        super(props);
        this.state = {
            login: "",
            password: "",
            confirm: "",
        };
    }

    isPasswordStrong = (password) => {
        const reasons = [];

        if (password.length < 8) {
            reasons.push("минимум 8 символов");
        }

        if (password.length > 100) {
            reasons.push("максимум 100 символов");
        }

        if (!/[a-z]/.test(password)) {
            reasons.push("хотя бы одна строчная буква");
        }

        if (!/[A-Z]/.test(password)) {
            reasons.push("хотя бы одна заглавная буква");
        }

        if (!/[0-9]/.test(password)) {
            reasons.push("хотя бы одна цифра");
        }

        if (!/[!@#$%^&*()_+\-=[\]{};':"\\|,.<>/?`~]/.test(password)) {
            reasons.push("хотя бы один специальный символ");
        }

        return { valid: reasons.length === 0, reasons };
    };

    handlerSubmit = (e) => {
        if (e) e.preventDefault();
        const { func } = this.props;
        const { login, password, confirm } = this.state;

        if (login.length < 3) {
            showWarning("Логин должен содержать минимум 3 символа");
            return;
        }

        if (login.length > 100) {
            showWarning("Логин слишком длинный");
            return;
        }

        if (password !== confirm) {
            showWarning("Пароли не совпадают");
            return;
        }

        const strength = this.isPasswordStrong(password);
        if (!strength.valid) {
            showWarning("Пароль не соответствует требованиям: " + strength.reasons.join(", "));
            return;
        }

        func({ login: login, password: password, confirm: confirm });
    };

    render() {
        return (
            <form className="login" onSubmit={this.handlerSubmit}>
                <AuthField
                    id="reg-login"
                    label="Логин"
                    type="text"
                    autoComplete="username"
                    placeholder="Введите имя пользователя"
                    value={this.state.login}
                    onChange={(e) => this.setState({ login: e.target.value })}
                />
                <AuthField
                    id="reg-password"
                    label="Пароль"
                    type="password"
                    autoComplete="new-password"
                    placeholder="Введите пароль"
                    value={this.state.password}
                    onChange={(e) => this.setState({ password: e.target.value })}
                />
                <AuthField
                    id="reg-confirm"
                    label="Повтор пароля"
                    type="password"
                    autoComplete="new-password"
                    placeholder="Повторите пароль"
                    value={this.state.confirm}
                    onChange={(e) => this.setState({ confirm: e.target.value })}
                />
                <button type="submit" className="login-submit">
                    Зарегистрироваться
                </button>
            </form>
        );
    }
}

export default RegForm;
