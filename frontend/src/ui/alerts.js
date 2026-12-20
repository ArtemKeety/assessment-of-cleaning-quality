import Swal from "sweetalert2";

const CONFIRM_COLOR = "#0d9488";
const CANCEL_COLOR = "#d33";

export const errorText = (error) => {
    if (!error) return "";
    if (typeof error === "string") return error;
    return error.response?.data?.message || error.message || String(error);
};

export const showError = (error) =>
    Swal.fire({
        title: "Ошибка",
        text: errorText(error),
        icon: "error",
    });

export const showWarning = (text, title = "Внимание") =>
    Swal.fire({
        title,
        text,
        icon: "warning",
    });

export const showSuccess = (title, text) => Swal.fire(title, text, "success");

export const confirmAction = async ({ title, text, confirmText, confirmColor } = {}) => {
    const result = await Swal.fire({
        title,
        text,
        icon: "question",
        showCancelButton: true,
        confirmButtonColor: confirmColor || CONFIRM_COLOR,
        cancelButtonColor: CANCEL_COLOR,
        confirmButtonText: confirmText,
        cancelButtonText: "Отмена",
    });

    return Boolean(result.isConfirmed);
};
