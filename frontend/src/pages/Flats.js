import React from "react";
import { BsFillPatchPlusFill } from "react-icons/bs";
import Button from "../components/button";
import AddFlat from "../components/addflat";
import ModalPortal from "../components/ModalPortal";
import "../css/flatDetails.css";
import Flat from "../components/flat";
import { addFlat, getFlats } from "../api";
import { confirmAction, showError, showSuccess } from "../ui/alerts";

class Flats extends React.Component {
    constructor(props) {
        super(props);
        this.state = {
            showAddModal: false,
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

    fetchFlats = (token) => {
        getFlats(token)
            .then((res) => {
                const flats = res.data || [];
                this.setState({ flats });
            })
            .catch((error) => {
                console.error("Ошибка при получении квартир:", error);
            });
    };

    openModal = () => this.setState({ showAddModal: true });
    closeModal = () => this.setState({ showAddModal: false });

    handleAddFlat = async (formData) => {
        const confirmed = await confirmAction({
            text: "Вы уверены, что хотите добавить квартиру?",
            confirmText: "Да, добавить",
        });
        if (confirmed) this.reqAddFlat(formData);
    };

    reqAddFlat = (formData) => {
        const { session } = this.props;
        addFlat(formData, session)
            .then((res) => {
                const newFlat = {
                    id: res.data.id,
                    name: res.data.name,
                    preview: res.data.preview,
                };

                const updatedFlats = [...this.state.flats, newFlat];
                this.setState({ flats: updatedFlats });
                showSuccess("Успех", "Квартира успешно добавлена.");
                this.closeModal();
            })
            .catch((error) => {
                console.error("Ошибка при добавлении:", error);
                showError(error);
            });
    };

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
                    {this.state.flats.map((flat) => (
                        <Flat
                            key={flat.id}
                            flat={flat}
                            onDetail={() => this.props.navigate(`/flats/${flat.id}`)}
                            session={this.props.session}
                            navigate={this.props.navigate}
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
