import { API_BASE_URL } from "./constants";

/**
 * Generic POST request utility.
 * @param {string} endpoint - The API endpoint (e.g., 'query').
 * @param {object} payload - The request body data.
 * @returns {Promise<object>} The response data.
 */
async function postData(endpoint, payload) {
    try {
        const response = await fetch(`${API_BASE_URL}/${endpoint}`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload),
        });

        if (!response.ok) {
            const errorData = await response.json();
            throw new Error(`API Error ${response.status}: ${errorData.detail || 'Unknown error'}`);
        }

        return response.json();
    } catch (error) {
        console.error(`Error in ${endpoint}:`, error.message);
        // Re-throw the error for component error handling
        throw error;
    }
}

/**
 * Generic GET request utility.
 * @param {string} endpoint - The API endpoint (e.g., 'history/list').
 * @returns {Promise<object>} The response data.
 */
async function getData(endpoint) {
    try {
        const response = await fetch(`${API_BASE_URL}/${endpoint}`);

        if (!response.ok) {
            const errorData = await response.json();
            throw new Error(`API Error ${response.status}: ${errorData.detail || 'Unknown error'}`);
        }

        return response.json();
    } catch (error) {
        console.error(`Error in ${endpoint}:`, error.message);
        // Re-throw the error for component error handling
        throw error;
    }
}

// --- Specific API Calls ---

export const fetchHistoryMetadata = async () => {
    return getData('history/list');
};

export const fetchDocumentMetadata = async () => {
    return getData('metadata');
};

export const fetchChatTranscript = async (sessionName) => {
    return getData(`history/${sessionName}`);
};

export const sendQuery = async (query, courseFilter) => {
    const payload = { query, course_filter: courseFilter };
    // Using the standard query endpoint (API 5)
    return postData('query', payload);
};

export const uploadFile = async (sourceFilePath, courseName) => {
    const payload = { source_file_path: sourceFilePath, course_name: courseName };
    // Using the manual upload endpoint (API 2)
    return postData('upload_file', payload);
};

export const deleteHistorySessions = async (sessionNames) => {
    const payload = { session_names: sessionNames };
    // Using the clear history endpoint (API 9)
    return postData('history/clear', payload);
};
