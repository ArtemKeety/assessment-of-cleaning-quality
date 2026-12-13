import React from "react";
import { BsFillPatchPlusFill } from "react-icons/bs";
import Button from "../components/button";
import AddFlat from "../components/addflat";
import ModalPortal from "../components/ModalPortal";
import '../css/addflat.css';
import '../css/flatDetails.css';
import '../css/loaderFull.css'
import axios from "axios";
import Flat from "../components/flat";
import Swal from "sweetalert2";

const BaseUrl = process.env.REACT_APP_BASE_URL;


class Flats extends React.Component {
    constructor(props) {
        super(props);

        const token = props.session || "";

        this.state = {
            showAddModal: false,
            session: token || "",
            flats: [],
        };

    }

    componentDidMount() {
        if (this.props.session) {
            this.fetchFlats(this.props.session);
        }
    }

    componentDidUpdate(prevProps) {
        if (this.props.session && this.props.session !== prevProps.session) {
            this.fetchFlats(this.props.session);
        }
    }

    // Запрос квартир с сервера
    fetchFlats = (token) => {

        axios.get(`${BaseUrl}/flat/api/v1/all`, {
            headers: {
                Authorization: `Bearer ${token}`
            }
        })
            .then((res) => {
                const flats = res.data || [];
                this.setState({ flats });
            })
            .catch((error) => {
                console.error('Ошибка при получении квартир:', error);
            })
    }

    openModal = () => this.setState({ showAddModal: true });
    closeModal = () => this.setState({ showAddModal: false });

    handleAddFlat = (formData) => {
        Swal.fire({
            text: "Вы уверены, что хотите добавить квартиру?",
            icon: 'question',
            showCancelButton: true,
            confirmButtonColor: '#0d9488',
            cancelButtonColor: '#d33',
            confirmButtonText: 'Да, добавить',
            cancelButtonText: 'Отмена'
        }).then((result) => {
            if (result.isConfirmed) {
                this.reqAddFlat(formData);
            }
        });
    }

    reqAddFlat = (formData) => {
        const { session } = this.props;
        axios.post(`${BaseUrl}/flat/api/v1/add`, formData, {
            headers: {
                'Authorization': `Bearer ${session}`
            }
        }).then(res => {
            // Создаем новую квартиру
            const newFlat = {
                id: res.data.id,
                name: res.data.name,
                preview: res.data.preview
            };

            // Обновляем состояние
            const updatedFlats = [...this.state.flats, newFlat];
            this.setState({ flats: updatedFlats });
            Swal.fire("Успех", "Квартира успешно добавлена.", "success");
            this.closeModal();
        }).catch(error => {
            console.error('Ошибка при добавлении:', error);
            Swal.fire({ title: "Ошибка", text: error.response?.data?.message || error.message, icon: "error" });
        });
    }


    render() {
        return (
            <main className="page">
                <div className="page-header">
                    <div className="page-header-text">
                        <h1 className="page-title">Квартиры</h1>
                        <p className="page-subtitle">
                            Эталонные фото и создание отчётов по уборке
                        </p>
                    </div>
                    <div className="page-actions">
                        <Button
                            icon={<BsFillPatchPlusFill />}
                            func={this.openModal}
                            buttonName="Добавить квартиру"
                            className="add-flat"
                        />
                    </div>
                </div>

                {this.state.showAddModal && (
                    <ModalPortal sheetClassName="modal-sheet--form">
                        <div className="flatdetails-header">
                            <h2 className="flatdetails-title">Новая квартира</h2>
                            <button
                                type="button"
                                className="flatdetails-close"
                                onClick={this.closeModal}
                                aria-label="Закрыть"
                            >
                                ×
                            </button>
                        </div>
                        <div className="flatdetails-body">
                            <AddFlat onAdd={this.handleAddFlat} />
                        </div>
                    </ModalPortal>
                )}

                <div className="flats-list">
                    {this.state.flats.map(flat => (
                        <Flat
                            key={flat.id}
                            flat={flat}
                            onDetail={() => this.props.navigate(`/flats/${flat.id}`)}
                            session={this.props.session}
                        />
                    ))}

                    {this.state.flats.length === 0 && (
                        <div className="empty-state">
                            Пока нет квартир. Нажмите «Добавить квартиру», чтобы начать.
                        </div>
                    )}
                </div>
            </main>
        );
    }
}

export default Flats;
