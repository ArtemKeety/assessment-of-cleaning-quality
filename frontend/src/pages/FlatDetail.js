import React from "react";
import PhotoGallery from "../components/PhotoGallery";
import { getFlatDetails } from "../api";
import { showError } from "../ui/alerts";

class FlatDetails extends React.Component {
    constructor(props) {
        super(props);
        this.state = {
            details: [],
            isLoad: false,
        };
    }

    componentDidMount() {
        if (this.props.session) {
            this.fetchFlatDetails(this.props.session);
        }
    }

    componentDidUpdate(prevProps) {
        if (this.props.id !== prevProps.id || this.props.session !== prevProps.session) {
            if (this.props.session) {
                this.setState({ details: [] }, () => {
                    this.fetchFlatDetails(this.props.session);
                });
            }
        }
    }

    handleClose = () => {
        const { navigate } = this.props;
        if (typeof navigate === "function") {
            navigate("/flats");
        }
    };

    fetchFlatDetails = (token) => {
        this.setState({ isLoad: true });
        getFlatDetails(this.props.id, token)
            .then((res) => {
                this.setState({
                    details: res.data || [],
                    isLoad: false,
                });
            })
            .catch((error) => {
                this.setState({ isLoad: false });
                showError(error);
            });
    };

    render() {
        const { details, isLoad } = this.state;

        return (
            <PhotoGallery
                title="Детали квартиры"
                onClose={this.handleClose}
                details={details}
                isLoading={isLoad}
                emptyText="Фотографии не найдены."
                folder="flat"
                mainAlt="Основное фото"
            />
        );
    }
}

export default FlatDetails;
