import React from "react";
import { Routes, Route, useNavigate } from "react-router-dom";

import Flats from "./pages/Flats";          // ⬅️ путь под себя
import FlatDetails from "./components/FlatDetails"; // ⬅️ путь под себя

const FlatsPage = ({ session }) => {
    const navigate = useNavigate();

    return (
        <>
            {/* Список квартир ВСЕГДА под модалкой */}
            <Flats session={session} navigate={navigate} />

            {/* Вложенные роуты относительно /flats */}
            <Routes>
                {/* /flats/:id → показываем модальное окно */}
                <Route path=":id" element={<FlatDetails session={session} />} />
            </Routes>
        </>
    );
};

export default FlatsPage;
