import React from "react";
import Aside from "./components/aside";
import { Routes, Route, useNavigate, useMatch } from "react-router-dom";
import logo from "./image/mr_proper.jpg";
import "./css/main_img.css";
import axios from "axios";
import LoginForm from "./components/login_form";
import RegForm from "./components/reg";
import Cookies from "js-cookie";
import "./css/modal.css";
import "./css/loader.css";
import Swal from "sweetalert2";
import Flats from "./pages/Flats";
import Reports from "./pages/Reports";
import FlatDetails from "./pages/FlatDetail";
import "./css/loaderFull.css";

const BaseUrl = process.env.REACT_APP_BASE_URL;

axios.defaults.timeout = 10000; // 20 секунд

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

class App extends React.Component {
    constructor(props) {
        super(props);
        const token = Cookies.get("session");

        this.state = {
            isAuth: false,
            session: token || "",
            isLoading: true, // локальная загрузка для модалки логина
            isReg: false,
            isLoad: false, // глобальная загрузка для запросов
            error: "",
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
        }, 30000); // 30 секунд
    };

    setupInterceptors = () => {
        // ✅ не ставим интерсепторы повторно (иначе activeRequests улетает в космос)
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
                // запрос даже не ушёл — уменьшим счётчик
                this.activeRequests = Math.max(0, this.activeRequests - 1);
                if (this.activeRequests === 0) this.setState({ isLoad: false });
                return Promise.reject(error);
            }
        );

        this.resId = axios.interceptors.response.use(
            (response) => {
                if (response.headers["authorization"]) {
                    const token = response.headers["authorization"].replace("Bearer ", "");
                    Cookies.set("session", token, { expires: 1 });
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
                    this.setState({ isAuth: false });
                    Cookies.remove("session");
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

        axios
            .get(`${BaseUrl}/user/api/v1/check-auth`, {
                headers: { Authorization: `Bearer ${token}` },
            })
            .then(() => {
                this.setState({ isAuth: true });
            })
            .catch((error) => {
                console.log(error);
                this.setState({ isAuth: false, session: "" });
                Cookies.remove("session");
            });
    }

    componentWillUnmount() {
        // ✅ чистим интерсепторы (на случай hot reload / повторных mount)
        if (this.reqId !== undefined) axios.interceptors.request.eject(this.reqId);
        if (this.resId !== undefined) axios.interceptors.response.eject(this.resId);

        if (this.loaderTimeout) clearTimeout(this.loaderTimeout);
    }

    handleLoginClick = (data) => {
        Swal.fire({
            text: "Вы уверены, что хотите войти?",
            icon: "question",
            showCancelButton: true,
            confirmButtonColor: "#4cd630ff",
            cancelButtonColor: "#d33",
            confirmButtonText: "Да, войти",
            cancelButtonText: "Отмена",
        }).then((result) => {
            if (result.isConfirmed) this.loginFunc(data);
        });
    };

    handleRegClick = (data) => {
        Swal.fire({
            text: "Вы уверены, что хотите зарегистрироваться?",
            icon: "question",
            showCancelButton: true,
            confirmButtonColor: "#4cd630ff",
            cancelButtonColor: "#d33",
            confirmButtonText: "Да, зарегистрироваться",
            cancelButtonText: "Отмена",
        }).then((result) => {
            if (result.isConfirmed) this.RegFunc(data);
        });
    };

    handleLogoutClick = (token) => {
        Swal.fire({
            title: "Выход",
            text: "Вы уверены, что хотите выйти?",
            icon: "question",
            showCancelButton: true,
            confirmButtonColor: "#3085d6",
            cancelButtonColor: "#d33",
            confirmButtonText: "Да, выйти",
            cancelButtonText: "Отмена",
        }).then((result) => {
            if (result.isConfirmed) this.LogoutFunc(token);
        });
    };

    RegFunc = (data) => {
        this.setState({ error: "" });

        axios
            .post(`${BaseUrl}/user/api/v1/sign-up`, {
                login: data.login,
                password: data.password,
                confirm: data.confirm,
            })
            .then((res) => {
                Cookies.set("session", res.data.session, { expires: 1 });
                this.setState({ isAuth: true, session: res.data.session }, () => {
                    this.props.navigate("/");
                });
                Swal.fire("Успех", "Вы успешно зарегистрировались", "success");
            })
            .catch((error) => {
                this.setState({ isAuth: false });
                Swal.fire({ title: "Ошибка", text: error.response?.data?.message || error.message, icon: "error" });
            });
    };

    loginFunc = (data) => {
        this.setState({ error: "" });

        axios
            .post(`${BaseUrl}/user/api/v1/sign-in`, {
                login: data.login,
                password: data.password,
            })
            .then((res) => {
                Cookies.set("session", res.data.session, { expires: 1 });
                this.setState({ isAuth: true, session: res.data.session });
            })
            .catch((error) => {
                this.setState({ isAuth: false });
                Swal.fire({ title: "Ошибка", text: error.response?.data?.message || error.message, icon: "error" });
            });
    };

    LogoutFunc = (token) => {
        this.setState({ error: "" });

        axios
            .post(
                `${BaseUrl}/user/api/v1/logout`,
                {},
                { headers: { Authorization: `Bearer ${token}` } }
            )
            .then(() => {
                this.setState({ isAuth: false, session: "" });
                Cookies.remove("session");
            })
            .catch((error) => {
                Swal.fire({ title: "Ошибка", text: error.response?.data?.message || error.message, icon: "error" });
            });
    };

    render() {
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
                                <div style={{ padding: 20 }}>
                                    <img src={logo} alt="Mr. Proper" />
                                </div>
                            }
                        />
                        <Route path="/flats/*" element={<FlatsPage session={this.state.session} />} />
                        <Route path="/reports" element={<Reports session={this.state.session} />} />
                    </Routes>
                </div>

                {!this.state.isAuth && (
                    <div className="modal-overlay">
                        <div className="modal">
                            <div className="form-tabs">
                                <p
                                    className={`tab ${!this.state.isReg ? "active" : "inactive"}`}
                                    onClick={() => this.setState({ isReg: false, error: "" })}
                                >
                                    Войти
                                </p>
                                <p
                                    className={`tab ${this.state.isReg ? "active" : "inactive"}`}
                                    onClick={() => this.setState({ isReg: true, error: "" })}
                                >
                                    Регистрация
                                </p>
                            </div>

                            {this.state.isReg ? (
                                <RegForm func={(data) => this.handleRegClick(data)} />
                            ) : (
                                <LoginForm func={(data) => this.handleLoginClick(data)} />
                            )}
                        </div>
                    </div>
                )}
            </div>
        );
    }
}

// HOC to inject useNavigate into class component
function withNavigate(Component) {
    return function (props) {
        const navigate = useNavigate();
        return <Component {...props} navigate={navigate} />;
    };
}

export default withNavigate(App);
