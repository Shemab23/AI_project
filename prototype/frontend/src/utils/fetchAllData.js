import { useCallback, useContext } from 'react';
import {fetchHistoryMetadata,fetchDocumentMetadata,fetchChatTranscript} from "./utils";
import { UserContext } from '../context/UserContext';


const FetchData = () =>{
    const {
        setDocuments,
        setHistoryList,
        setCurrentChatTranscript,
        selectedCourse,
        setSelectedCourse,
        setIsLoading,
        setError,
        selectedSession,
        setSelectedSession
    } = useContext(UserContext);


    // fetchAllData.js (inside FetchData hook)


        const loadTranscript = useCallback(async (sessionMetadata) => {
            // ⭐ FIX 1: Add a check for undefined metadata ⭐
            if (!sessionMetadata || !sessionMetadata.name) {
                console.error("loadTranscript called without valid session metadata.");
                return;
            }

            setIsLoading(true);
            setError(null);
            try {
                // 1. Fetch the raw transcript from the API
                const result = await fetchChatTranscript(sessionMetadata.name);

                // 2. Transform the raw Q&A pairs into a flat, role-based message array
                const transformedTranscript = [];

                result.transcript.forEach(qaPair => {
                    // --- User Query Message ---
                    transformedTranscript.push({
                        key: `user-${qaPair.id}`,
                        role: 'user',
                        content: qaPair.user_query, // Use 'content' for clean rendering in the front-end
                        timestamp: new Date(qaPair.timestamp).toLocaleTimeString(),
                        // We map user_query to 'content' for the user message
                    });

                    // --- Model Response Message ---
                    if (qaPair.model_response) {
                        transformedTranscript.push({
                            key: `model-${qaPair.id}`,
                            role: 'model',
                            content: qaPair.model_response, // Use 'content' for clean rendering in the front-end
                            timestamp: new Date(qaPair.timestamp).toLocaleTimeString(),
                            // We map model_response to 'content' for the model message
                        });
                    }
                });

                // 3. Update State
                setCurrentChatTranscript(transformedTranscript);
                setSelectedSession(sessionMetadata);

            } catch (err) {
                console.error("Error loading transcript:", err);
                // Better error message
                setError("Could not load chat history. Check network and backend status.");
            } finally {
                setIsLoading(false);
            }
        }, [setIsLoading, setError, setCurrentChatTranscript, setSelectedSession]); // Dependencies preserved



    const fetchAllData = useCallback(async () => {
        setError(null); // USES setError
        try {
            // Fetch Documents
            const docData = await fetchDocumentMetadata();
            // Filter unique course names
            const courseNames = [...new Set(docData.map(d => d.course).filter(Boolean))];
            // debugging
            console.log("All data:",  docData );
            console.log("Fetched course names:", courseNames);
            setDocuments(courseNames); // USES setDocuments
            if (courseNames.length > 0 && selectedCourse === null) { // USES selectedCourse
                // Set default course filter to the first available course
                setSelectedCourse(courseNames[0]); // USES setSelectedCourse
            }

            // Fetch History
            const historyData = await fetchHistoryMetadata();
            // Sort newest first based on 'time'
            setHistoryList(historyData.sort((a, b) => new Date(b.time) - new Date(a.time))); // USES setHistoryList

            if (historyData.length > 0 && !selectedSession) { // USES selectedSession
                // Load the transcript of the most recent session automatically
                const latestSession = historyData[0];
                await loadTranscript(latestSession); // USES loadTranscript
            }

        } catch (err) {
            console.error(err);
            setError('Failed to load initial data. Ensure backend is running at http://127.0.0.1:8001.'); // USES setError
        }
    }, [
        // Dependencies used inside fetchAllData:
        selectedCourse,
        selectedSession,
        loadTranscript,
        setDocuments,
        setError,
        setHistoryList,
        setSelectedCourse,
    ]); // All dependencies are now correctly listed

    return [fetchAllData, loadTranscript];
}

export default FetchData;

//  a hook that provides fetchAllData and loadTranscript functions
