import React from "react";
import '../css/login.css'
import Swal from "sweetalert2";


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
            Swal.fire({ title: "Внимание", text: 'Нет логина', icon: "warning" });
            return;
        }

        if (password.length < 3) {
            Swal.fire({ title: "Внимание", text: 'Нет пароля', icon: "warning" });
            return;
        }

        if (password.length > 100) {
            Swal.fire({ title: "Внимание", text: 'Пароль слишком большой', icon: "warning" });
            return;
        }

        if (login.length > 100) {
            Swal.fire({ title: "Внимание", text: 'Логин слишком большой', icon: "warning" });
            return;
        }


        func({ login: login, password: password })
    }


    render() {
        return (
            <form className="login" onSubmit={this.handlerSubmit}>
                <div className="login-field">
                    <label className="login-label" htmlFor="auth-login">Логин</label>
                    <input
                        id="auth-login"
                        type="text"
                        autoComplete="username"
                        placeholder="Введите имя пользователя"
                        value={this.state.login}
                        onChange={(e) => this.setState({ login: e.target.value })}
                    />
                </div>
                <div className="login-field">
                    <label className="login-label" htmlFor="auth-password">Пароль</label>
                    <input
                        id="auth-password"
                        type="password"
                        autoComplete="current-password"
                        placeholder="Введите пароль"
                        value={this.state.password}
                        onChange={(e) => this.setState({ password: e.target.value })}
                    />
                </div>
                <button type="submit" className="login-submit">
                    Войти
                </button>
            </form>
        );
    }
};


export default LoginForm;
