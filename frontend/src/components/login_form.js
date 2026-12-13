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

    handlerSubmit = () => {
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
            <form className="login">
                <input type="text" placeholder="Введите имя пользователя" onChange={(e) => this.setState({ login: e.target.value })} />
                <input type="password" placeholder="Введите пароль пользователя" onChange={(e) => this.setState({ password: e.target.value })} />
                <button type="button" onClick={() => this.handlerSubmit()}>
                    Войти
                </button>
            </form>
        );
    }
};


export default LoginForm;