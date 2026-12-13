import React from "react";
import { createPortal } from "react-dom";

/**
 * True modal layer on document.body:
 * - covers full viewport (incl. aside)
 * - locks page scroll
 * - backdrop / Escape do not dismiss (only the close button)
 */
class ModalPortal extends React.Component {
    componentDidMount() {
        this.prevOverflow = document.body.style.overflow;
        this.prevPaddingRight = document.body.style.paddingRight;

        const scrollbar = window.innerWidth - document.documentElement.clientWidth;
        document.body.style.overflow = "hidden";
        if (scrollbar > 0) {
            document.body.style.paddingRight = `${scrollbar}px`;
        }
        document.body.classList.add("modal-open");
        document.addEventListener("keydown", this.handleKeyDown, true);
    }

    componentWillUnmount() {
        document.body.style.overflow = this.prevOverflow || "";
        document.body.style.paddingRight = this.prevPaddingRight || "";
        document.body.classList.remove("modal-open");
        document.removeEventListener("keydown", this.handleKeyDown, true);
    }

    handleKeyDown = (e) => {
        if (e.key === "Escape") {
            e.preventDefault();
            e.stopPropagation();
        }
    };

    handleBackdropPointer = (e) => {
        // Only the dimmed backdrop — never the dialog sheet / its controls
        if (e.target === e.currentTarget) {
            e.preventDefault();
            e.stopPropagation();
        }
    };

    handleSheetPointer = (e) => {
        e.stopPropagation();
    };

    render() {
        const { children, overlayClassName, sheetClassName, wide } = this.props;
        const overlayCls = ["flatdetails-overlay", overlayClassName].filter(Boolean).join(" ");
        const sheetCls = [
            "flatdetails-modal",
            wide ? "modal-sheet--wide" : null,
            sheetClassName,
        ]
            .filter(Boolean)
            .join(" ");

        return createPortal(
            <div
                className={overlayCls}
                role="dialog"
                aria-modal="true"
                onMouseDown={this.handleBackdropPointer}
                onClick={this.handleBackdropPointer}
            >
                <div
                    className={sheetCls}
                    onMouseDown={this.handleSheetPointer}
                    onClick={this.handleSheetPointer}
                >
                    {children}
                </div>
            </div>,
            document.body
        );
    }
}

export default ModalPortal;
