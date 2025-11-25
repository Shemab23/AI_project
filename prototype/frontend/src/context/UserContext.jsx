import { createContext, useState, useMemo, useCallback } from 'react';

const UserContext = createContext();

const UserProvider = ({ children }) => {

    // --- State Management ---
    const [isSidebarOpen, setIsSidebarOpen] = useState(true);
    const [documents, setDocuments] = useState([]); // List of available courses/documents
    const [historyList, setHistoryList] = useState([]); // List of chat sessions
    const [currentChatTranscript, setCurrentChatTranscript] = useState([]); // Messages for the current session
    const [selectedCourse, setSelectedCourse] = useState(null); // The course filter chosen by the user
    const [query, setQuery] = useState('');
    const [isLoading, setIsLoading] = useState(false);
    const [error, setError] = useState(null);
    const [selectedSession, setSelectedSession] = useState(null); // Metadata of the selected session
    const [isUploadModalOpen, setIsUploadModalOpen] = useState(false);
    const [isUploading, setIsUploading] = useState(false);
    // --- Memoized Functions (Essential for complex operations like API calls) ---
    // Assuming fetchChatTranscript is defined somewhere or passed down, I'll add a placeholder with useCallback.
    // Replace this placeholder with your actual implementation if it's within this file.
    const fetchChatTranscript = useCallback(async (sessionId) => {
        // Your actual API call logic goes here
        console.log(`Fetching transcript for session: ${sessionId}`);
        return { transcript: [] };
    }, []);


    // ⭐ FIX: Use useMemo to stabilize the context object reference ⭐
    const contextValue = useMemo(() => ({
        // State values
        isSidebarOpen,
        documents,
        historyList,
        currentChatTranscript,
        selectedCourse,
        query,
        isLoading,
        error,
        selectedSession,

        // State setters
        setIsSidebarOpen,
        setDocuments,
        setHistoryList,
        setCurrentChatTranscript,
        setSelectedCourse,
        setQuery,
        setIsLoading,
        setError,
        setSelectedSession,
        isUploadModalOpen,
        setIsUploadModalOpen,
        isUploading,
        setIsUploading,

        // Memoized functions
        fetchChatTranscript, // Included from the useCallback above
    }), [
        // Dependencies: Only create a new object if one of these values changes
        isSidebarOpen,
        documents,
        historyList,
        currentChatTranscript,
        selectedCourse,
        query,
        isLoading,
        error,
        selectedSession,
        fetchChatTranscript,
        isUploadModalOpen,
        setIsUploadModalOpen,
        isUploading,
        setIsUploading,
        // No need to include setters from `useState` or `fetchChatTranscript` (if it uses `useCallback` with stable deps)
    ]);


    return (
        <UserContext.Provider value={contextValue}>
            {children}
        </UserContext.Provider>
    );
};

export { UserContext, UserProvider };
