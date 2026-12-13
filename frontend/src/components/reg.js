import React from "react";
import '../css/login.css'
import Swal from "sweetalert2";

class RegForm extends React.Component {
    constructor(props) {
        super(props);
        this.state = {
            login: "",
            password: "",
            confirm: ""
        };
    }

    isPasswordStrong = (password) => {
        const reasons = [];

        if (password.length < 8) {
            reasons.push('минимум 8 символов');
        }

        if (password.length > 100) {
            reasons.push('максимум 100 символов');
        }

        if (!/[a-z]/.test(password)) {
            reasons.push('хотя бы одна строчная буква');
        }

        if (!/[A-Z]/.test(password)) {
            reasons.push('хотя бы одна заглавная буква');
        }

        if (!/[0-9]/.test(password)) {
            reasons.push('хотя бы одна цифра');
        }

        if (!/[!@#$%^&*()_+\-=[\]{};':"\\|,.<>/?`~]/.test(password)) {
            reasons.push('хотя бы один специальный символ');
        }

        return { valid: reasons.length === 0, reasons };
    }

    handlerSubmit = (e) => {
        if (e) e.preventDefault();
        const { func } = this.props;
        const { login, password, confirm } = this.state;

        if (login.length < 3) {
            Swal.fire({ title: "Внимание", text: 'Логин должен содержать минимум 3 символа', icon: "warning" });
            return;
        }

        if (login.length > 100) {
            Swal.fire({ title: "Внимание", text: 'Логин слишком длинный', icon: "warning" });
            return;
        }

        if (password !== confirm) {
            Swal.fire({ title: "Внимание", text: 'Пароли не совпадают', icon: "warning" });
            return;
        }

        const strength = this.isPasswordStrong(password);
        if (!strength.valid) {
            Swal.fire({ title: "Внимание", text: 'Пароль не соответствует требованиям: ' + strength.reasons.join(', '), icon: "warning" });
            return;
        }

        func({ login: login, password: password, confirm: confirm })
    }

    render() {
        return (
            <form className="login" onSubmit={this.handlerSubmit}>
                <div className="login-field">
                    <label className="login-label" htmlFor="reg-login">Логин</label>
                    <input
                        id="reg-login"
                        type="text"
                        autoComplete="username"
                        placeholder="Введите имя пользователя"
                        value={this.state.login}
                        onChange={(e) => this.setState({ login: e.target.value })}
                    />
                </div>
                <div className="login-field">
                    <label className="login-label" htmlFor="reg-password">Пароль</label>
                    <input
                        id="reg-password"
                        type="password"
                        autoComplete="new-password"
                        placeholder="Введите пароль"
                        value={this.state.password}
                        onChange={(e) => this.setState({ password: e.target.value })}
                    />
                </div>
                <div className="login-field">
                    <label className="login-label" htmlFor="reg-confirm">Повтор пароля</label>
                    <input
                        id="reg-confirm"
                        type="password"
                        autoComplete="new-password"
                        placeholder="Повторите пароль"
                        value={this.state.confirm}
                        onChange={(e) => this.setState({ confirm: e.target.value })}
                    />
                </div>
                <button type="submit" className="login-submit">
                    Зарегистрироваться
                </button>
            </form>
        );
    }
};


export default RegForm;
