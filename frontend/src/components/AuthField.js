import React from "react";

function AuthField({
    id,
    label,
    type = "text",
    autoComplete,
    placeholder,
    value,
    onChange,
}) {
    return (
        <div className="login-field">
            <label className="login-label" htmlFor={id}>{label}</label>
            <input
                id={id}
                type={type}
                autoComplete={autoComplete}
                placeholder={placeholder}
                value={value}
                onChange={onChange}
            />
        </div>
    );
}

export default AuthField;
