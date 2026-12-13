import React from "react";
import '../css/addflat.css';
import Swal from "sweetalert2";

class AddFlat extends React.Component {
    constructor(props) {
        super(props);
        this.state = {
            name: "",
            photos: [] // each item: { file: File, url: objectURL }
        }
        this.fileInputRef = React.createRef();
    }

    handleFiles = (e) => {
        const files = Array.from(e.target.files || []);
        if (files.length === 0) return;

        const items = files.map(f => ({ file: f, url: URL.createObjectURL(f) }));
        this.setState(prev => ({ photos: prev.photos.concat(items) }));
        e.target.value = null;
    }

    removePhoto = (index) => {
        this.setState(prev => {
            const photos = prev.photos.slice();
            const removed = photos.splice(index, 1)[0];
            if (removed && removed.url) {
                URL.revokeObjectURL(removed.url);
            }
            return { photos };
        });
    }

    componentWillUnmount() {
        this.state.photos.forEach(p => p.url && URL.revokeObjectURL(p.url));
    }

    handleSubmit = (e) => {
        e.preventDefault();
        const { name, photos } = this.state;

        if (this.props.onAdd && photos.length > 0 && name.trim().length > 0) {
            const fd = new FormData();
            fd.append('name', name);
            photos.forEach((p, i) => fd.append('photos', p.file));
            this.props.onAdd(fd);
            this.clearForm();
            return;
        }
        Swal.fire({ title: "Ошибка", text: 'Пожалуйста, добавьте фотографии и введите название.', icon: "warning" });
    }

    clearForm = () => {
        this.state.photos.forEach(p => p.url && URL.revokeObjectURL(p.url));
        this.setState({ name: '', photos: [] });
        if (this.fileInputRef.current) {
            this.fileInputRef.current.value = '';
        }
    }

    openFileDialog = () => {
        if (this.fileInputRef.current) {
            this.fileInputRef.current.click();
        }
    }

    render() {
        return (
            <form className="add-flat-form" onSubmit={this.handleSubmit}>
                <input
                    type="text"
                    placeholder="Введите название"
                    value={this.state.name}
                    onChange={(e) => this.setState({ name: e.target.value })}
                />

                <input
                    ref={this.fileInputRef}
                    type="file"
                    accept="image/*"
                    multiple
                    onChange={this.handleFiles}
                    style={{ display: 'none' }}
                />
                <button type="button" onClick={this.openFileDialog} className="button file-upload-btn">Выбрать фотографии</button>

                {this.state.photos.length > 0 && (
                    <div className="photos-preview">
                        {this.state.photos.map((p, idx) => (
                            <div key={idx} className="photo-item">
                                <img src={p.url} alt={`photo-${idx}`} />
                                <button type="button" onClick={(e) => { e.preventDefault(); this.removePhoto(idx); }} className="photo-remove-btn">×</button>
                            </div>
                        ))}
                    </div>
                )}

                <button type="submit" className="button add-flat-form-submit">Добавить</button>
            </form>
        );
    }
}


export default AddFlat;