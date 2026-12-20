import React from "react";
import Aside from "./components/aside";
import { Routes, Route, Navigate, useNavigate, useMatch } from "react-router-dom";
import logo from "./image/mr_proper.jpg";
import "./css/button.css";
import axios from "axios";
import Flats from "./pages/Flats";
import Reports from "./pages/Reports";
import FlatDetails from "./pages/FlatDetail";
import ReportDetails from "./components/reportDetail";
import Auth from "./pages/Auth";
import "./css/loaderFull.css";
import {
    checkAuth,
    clearStoredSession,
    getStoredSession,
    logout,
    setStoredSession,
    signIn,
    signUp,
} from "./api";
import { confirmAction, showError, showSuccess } from "./ui/alerts";

const FlatsPage = ({ session }) => {
    const navigate = useNavigate();
    const match = useMatch("/flats/:id");
    const id = match?.params?.id;

    return (
        <>
            <Flats session={session} navigate={navigate} />
            {id && <FlatDetails session={session} navigate={navigate} id={id} />}
        </>
    );
};

const ReportsPage = ({ session }) => {
    const navigate = useNavigate();
    const match = useMatch("/reports/:id");
    const id = match?.params?.id;

    return (
        <>
            <Reports session={session} navigate={navigate} />
            {id && <ReportDetails key={id} session={session} navigate={navigate} id={id} />}
        </>
    );
};

class App extends React.Component {
    constructor(props) {
        super(props);
        const token = getStoredSession();

        this.state = {
            isAuth: false,
            session: token || "",
            isLoading: true,
            isLoad: false,
        };

        this.activeRequests = 0;
        this.interceptorsInstalled = false;
        this.loaderTimeout = null;

        this.loginFunc = this.loginFunc.bind(this);
        this.RegFunc = this.RegFunc.bind(this);
        this.LogoutFunc = this.LogoutFunc.bind(this);
    }

    startLoaderWatchdog = () => {
        if (this.loaderTimeout) clearTimeout(this.loaderTimeout);

        this.loaderTimeout = setTimeout(() => {
            this.activeRequests = 0;
            this.setState({ isLoad: false });
        }, 30000);
    };

    setupInterceptors = () => {
        if (this.interceptorsInstalled) return;
        this.interceptorsInstalled = true;

        this.reqId = axios.interceptors.request.use(
            (config) => {
                this.activeRequests += 1;
                this.setState({ isLoad: true });
                this.startLoaderWatchdog();
                return config;
            },
            (error) => {
                this.activeRequests = Math.max(0, this.activeRequests - 1);
                if (this.activeRequests === 0) this.setState({ isLoad: false });
                return Promise.reject(error);
            }
        );

        this.resId = axios.interceptors.response.use(
            (response) => {
                if (response.headers["authorization"]) {
                    const token = response.headers["authorization"].replace("Bearer ", "");
                    setStoredSession(token);
                    this.setState({ session: token });
                }

                this.activeRequests = Math.max(0, this.activeRequests - 1);
                if (this.activeRequests === 0) {
                    this.setState({ isLoad: false });
                    if (this.loaderTimeout) clearTimeout(this.loaderTimeout);
                }

                return response;
            },
            (error) => {
                if (error.response && error.response.status === 401) {
                    this.setState({ isAuth: false, session: "" });
                    clearStoredSession();
                }

                this.activeRequests = Math.max(0, this.activeRequests - 1);
                if (this.activeRequests === 0) {
                    this.setState({ isLoad: false });
                    if (this.loaderTimeout) clearTimeout(this.loaderTimeout);
                }

                return Promise.reject(error);
            }
        );
    };

    componentDidMount() {
        this.setupInterceptors();

        const token = this.state.session;
        if (!token) {
            this.setState({ isAuth: false, isLoading: false });
            return;
        }

        checkAuth(token)
            .then(() => {
                this.setState({ isAuth: true, isLoading: false });
            })
            .catch((error) => {
                console.log(error);
                this.setState({ isAuth: false, session: "", isLoading: false });
                clearStoredSession();
            });
    }

    componentWillUnmount() {
        if (this.reqId !== undefined) axios.interceptors.request.eject(this.reqId);
        if (this.resId !== undefined) axios.interceptors.response.eject(this.resId);

        if (this.loaderTimeout) clearTimeout(this.loaderTimeout);
    }

    handleLogoutClick = async (token) => {
        const confirmed = await confirmAction({
            title: "Выход",
            text: "Вы уверены, что хотите выйти?",
            confirmText: "Да, выйти",
        });
        if (confirmed) this.LogoutFunc(token);
    };

    RegFunc = (data) => {
        signUp(data)
            .then((res) => {
                setStoredSession(res.data.session);
                this.setState({ isAuth: true, session: res.data.session }, () => {
                    this.props.navigate("/");
                });
                showSuccess("Успех", "Вы успешно зарегистрировались");
            })
            .catch((error) => {
                this.setState({ isAuth: false });
                showError(error);
            });
    };

    loginFunc = (data) => {
        signIn(data)
            .then((res) => {
                setStoredSession(res.data.session);
                this.setState({ isAuth: true, session: res.data.session }, () => {
                    this.props.navigate("/");
                });
            })
            .catch((error) => {
                this.setState({ isAuth: false });
                showError(error);
            });
    };

    LogoutFunc = (token) => {
        logout(token)
            .then(() => {
                this.setState({ isAuth: false, session: "" });
                clearStoredSession();
                this.props.navigate("/login");
            })
            .catch((error) => {
                showError(error);
            });
    };

    render() {
        if (this.state.isLoading) {
            return (
                <div className="auth-page auth-page--loading">
                    <div className="blocking-card">
                        <div className="blocking-spinner" />
                        <div className="blocking-text">Загрузка…</div>
                    </div>
                </div>
            );
        }

        if (!this.state.isAuth) {
            return (
                <>
                    {this.state.isLoad && (
                        <div className="blocking-overlay">
                            <div className="blocking-card">
                                <div className="blocking-spinner" />
                                <div className="blocking-text">Загрузка…</div>
                            </div>
                        </div>
                    )}
                    <Routes>
                        <Route
                            path="/login"
                            element={
                                <Auth
                                    onLogin={this.loginFunc}
                                    onRegister={this.RegFunc}
                                />
                            }
                        />
                        <Route path="*" element={<Navigate to="/login" replace />} />
                    </Routes>
                </>
            );
        }

        return (
            <div className="HomePage">
                <Aside out_func={() => this.handleLogoutClick(this.state.session)} />
                {this.state.isLoad && (
                    <div className="blocking-overlay">
                        <div className="blocking-card">
                            <div className="blocking-spinner" />
                            <div className="blocking-text">Загрузка…</div>
                        </div>
                    </div>
                )}

                <div className="content-area">
                    <Routes>
                        <Route
                            path="/"
                            element={
                                <div className="page home-welcome">
                                    <img src={logo} alt="Assessment of Cleaning Quality" />
                                    <h1 className="home-welcome-title">Контроль качества уборки</h1>
                                    <p className="home-welcome-text">
                                        Сравнивайте фото квартир до и после уборки, создавайте отчёты
                                        и следите за результатом в одном месте.
                                    </p>
                                    <div className="home-welcome-actions">
                                        <button
                                            type="button"
                                            className="button add-flat"
                                            onClick={() => this.props.navigate("/flats")}
                                        >
                                            Перейти к квартирам
                                        </button>
                                        <button
                                            type="button"
                                            className="button btn-secondary"
                                            onClick={() => this.props.navigate("/reports")}
                                        >
                                            Смотреть отчёты
                                        </button>
                                    </div>
                                </div>
                            }
                        />
                        <Route path="/flats/*" element={<FlatsPage session={this.state.session} />} />
                        <Route path="/reports/*" element={<ReportsPage session={this.state.session} />} />
                        <Route path="/login" element={<Navigate to="/" replace />} />
                        <Route path="*" element={<Navigate to="/" replace />} />
                    </Routes>
                </div>
            </div>
        );
    }
}

function withNavigate(Component) {
    return function (props) {
        const navigate = useNavigate();
        return <Component {...props} navigate={navigate} />;
    };
}

export default withNavigate(App);
