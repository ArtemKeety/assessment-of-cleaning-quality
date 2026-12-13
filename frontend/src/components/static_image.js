

import React, { useState } from 'react';

function SmartImage({ src, alt = '', fallbackSrc = '/image/default.gif', className = '' }) {
    const [currentSrc, setCurrentSrc] = useState(src);
    const [isLoading, setIsLoading] = useState(true);

    return (
        <div className={`image-container ${className}`.trim()}>
            {isLoading && <div className="image-loader">Загрузка...</div>}

            <img
                src={currentSrc}
                alt={alt}
                className={`image-content ${className}`.trim()}
                onLoad={() => setIsLoading(false)}
                onError={() => {
                    setIsLoading(false);
                    if (fallbackSrc && currentSrc !== fallbackSrc) {
                        setCurrentSrc(fallbackSrc);
                    }
                }}
                style={{ opacity: isLoading ? 0 : 1 }}
            />
        </div>
    );
}


export default SmartImage;