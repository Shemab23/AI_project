// components/UploadModal.jsx

import React, { useState, useEffect, useRef } from 'react';
import { Button_motion as ButtonMotion } from '../motions/Button_motion.jsx';

const UploadModal = ({ isOpen, onClose, onUploadSubmit, isLoading }) => {
    const [filePath, setFilePath] = useState('');
    const [courseName, setCourseName] = useState('');
    const firstInputRef = useRef(null);

    // ✅ CORRECT: The useEffect Hook is called unconditionally at the top level.
    useEffect(() => {
        const handleEscape = (e) => {
            if (e.key === 'Escape' && !isLoading) {
                onClose();
            }
        };

        if (isOpen) {
            document.addEventListener('keydown', handleEscape);
            // Auto-focus the file path input when the modal opens
            firstInputRef.current?.focus();
        }

        return () => {
            document.removeEventListener('keydown', handleEscape);
        };
    }, [isOpen, onClose, isLoading]); // Depend on isOpen to re-run and attach/detach listeners

    // ❌ Conditional return must come after all Hook calls
    if (!isOpen) return null;

    const handleSubmit = (e) => {
        e.preventDefault();

        if (!filePath.trim()) {
            alert("Please enter a file path.");
            return;
        }

        onUploadSubmit(filePath.trim(), courseName.trim());

        // Clearing fields here provides immediate feedback, but the parent should manage
        // the overall success state cleanup.
        setFilePath('');
        setCourseName('');
    };

    return (
        // The overlay element
        <div
            className="fixed inset-0 bg-gray-600 bg-opacity-75 flex items-center justify-center z-50"
            role="dialog"
            aria-modal="true"
        >
            <div className="bg-white rounded-lg shadow-xl p-6 w-full max-w-md transform transition-all">
                <h2 className="text-xl font-semibold mb-4 text-indigo-600">📚 Upload Document</h2>

                <p className="text-sm text-gray-500 mb-4">
                    **⚠️ Note:** The path must be accessible **on the server's file system**.
                </p>

                <form >
                    <div className="mb-4">
                        <label htmlFor="filePath" className="block text-sm font-medium text-gray-700 mb-1">
                            Server File Path (e.g., /data/docs/file.pdf)
                        </label>
                        <input
                            ref={firstInputRef}
                            type="text"
                            id="filePath"
                            value={filePath}
                            onChange={(e) => setFilePath(e.target.value)}
                            // Removed disabled prop from inputs to ensure pasting/typing works
                            className="w-full p-2 border border-gray-300 rounded-lg focus:ring-indigo-500 focus:border-indigo-500"
                            placeholder="/path/to/your/file.pdf"
                        />
                    </div>

                    <div className="mb-6">
                        <label htmlFor="courseName" className="block text-sm font-medium text-gray-700 mb-1">
                            Course Name (Optional)
                        </label>
                        <input
                            type="text"
                            id="courseName"
                            value={courseName}
                            onChange={(e) => setCourseName(e.target.value)}
                            className="w-full p-2 border border-gray-300 rounded-lg focus:ring-indigo-500 focus:border-indigo-500"
                            placeholder="e.g., Advanced Development"
                        />
                    </div>

                    <div className="flex justify-end space-x-3">
                        <ButtonMotion
                            type="button"
                            onClick={onClose}
                            disabled={isLoading}
                            className="bg-gray-200 hover:bg-gray-300 text-gray-800 font-medium py-2 px-4 rounded-lg text-sm"
                        >
                            Cancel
                        </ButtonMotion>
                        <ButtonMotion
                            type="submit"
                            disabled={isLoading || !filePath.trim()}
                            onClick={handleSubmit}
                            className={`font-medium py-2 px-4 rounded-lg text-sm shadow-md ${isLoading || !filePath.trim() ? 'bg-indigo-400 cursor-not-allowed' : 'bg-indigo-600 hover:bg-indigo-700 text-white'}`}
                        >
                            {isLoading ? 'Processing...' : 'Upload & Process'}
                        </ButtonMotion>
                    </div>
                </form>
            </div>
        </div>
    );
};

export default UploadModal;
