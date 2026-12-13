import React from "react";
import { AiOutlineFormatPainter } from "react-icons/ai";
import LoginForm from "../components/login_form";
import RegForm from "../components/reg";
import "../css/login.css";

class Auth extends React.Component {
    constructor(props) {
        super(props);
        this.state = { isReg: false };
    }

    render() {
        const { isReg } = this.state;
        const { onLogin, onRegister } = this.props;

        return (
            <div className="auth-page">
                <aside className="auth-brand">
                    <div className="auth-brand-inner">
                        <div className="auth-brand-icon">
                            <AiOutlineFormatPainter />
                        </div>
                        <p className="auth-brand-eyebrow">Cleaning Quality</p>
                        <h1 className="auth-brand-title">Контроль качества уборки</h1>
                        <p className="auth-brand-text">
                            Сравнивайте эталон и результат, фиксируйте замечания
                            и храните отчёты в одном рабочем пространстве.
                        </p>
                        <ul className="auth-brand-list">
                            <li>Эталонные фото по квартирам</li>
                            <li>Сравнение до / после уборки</li>
                            <li>Отчёты с прогрессом проверки</li>
                        </ul>
                    </div>
                </aside>

                <main className="auth-main">
                    <div className="auth-card">
                        <div className="auth-card-header">
                            <h2 className="auth-card-title">
                                {isReg ? "Создать аккаунт" : "Вход в систему"}
                            </h2>
                            <p className="auth-card-subtitle">
                                {isReg
                                    ? "Заполните данные для регистрации"
                                    : "Введите логин и пароль, чтобы продолжить"}
                            </p>
                        </div>

                        <div className="auth-tabs" role="tablist">
                            <button
                                type="button"
                                role="tab"
                                aria-selected={!isReg}
                                className={`auth-tab ${!isReg ? "active" : ""}`}
                                onClick={() => this.setState({ isReg: false })}
                            >
                                Войти
                            </button>
                            <button
                                type="button"
                                role="tab"
                                aria-selected={isReg}
                                className={`auth-tab ${isReg ? "active" : ""}`}
                                onClick={() => this.setState({ isReg: true })}
                            >
                                Регистрация
                            </button>
                        </div>

                        {isReg ? (
                            <RegForm func={onRegister} />
                        ) : (
                            <LoginForm func={onLogin} />
                        )}
                    </div>
                </main>
            </div>
        );
    }
}

export default Auth;
