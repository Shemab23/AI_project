import{ API_BASE_URL } from "./constants";

/**
 * Calls the backend API to process a file from a local path.
 * @param {string} sourceFilePath - The local path to the file on the server's machine.
 * @param {string} courseName - The course name to associate with the document.
 * @returns {Promise<object>} The response data from the API.
 */
export async function uploadFileAndProcess(sourceFilePath, courseName) {
    const apiUrl = `${API_BASE_URL}/upload_file`; // Ensure this matches your server URL

    const payload = {
        source_file_path: sourceFilePath,
        course_name: courseName || "General Studies", // Use a default if none is provided
    };

    try {
        const response = await fetch(apiUrl, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(payload),
        });

        const data = await response.json();

        if (!response.ok) {
            // Throw an error if the status is 4xx or 5xx
            throw new Error(data.detail || `Upload failed with status ${response.status}`);
        }

        return data;
    } catch (error) {
        console.error("API Upload Error:", error);
        throw new Error(`File upload failed: ${error.message}`);
    }
}
