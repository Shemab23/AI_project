import React, { useEffect,useContext } from 'react';
import {Button_motion as ButtonMotion} from "./motions/Button_motion";
import {Slide_render as SlideRender} from "./motions/Slide_render";
import {sendQuery,fetchHistoryMetadata} from "./utils/utils";
import HemisLogo from "./components/logoSVG";
import { UserContext } from './context/UserContext';
import Sidebar from './components/Sidebar';
// import {fetchAllData,loadTranscript} from "./utils/fetchAllData";
import FetchData from "./utils/fetchAllData";
import {uploadFileAndProcess} from "./utils/upload";
import UploadModal from './components/UploadModal';


const App = () => {
    // --- State Management ---
    const {isSidebarOpen,setIsSidebarOpen,documents,setHistoryList,currentChatTranscript, setCurrentChatTranscript,selectedCourse,setSelectedCourse,query,setQuery,isLoading,setIsLoading,error,setError,
      selectedSession,setIsUploading,setIsUploadModalOpen,isUploadModalOpen,isUploading} = useContext(UserContext);// Metadata of the selected session

    const [fetchAllData, loadTranscript] = FetchData();// fetchAllData
    useEffect(() => {
        fetchAllData();// fetchAllData
    }, [fetchAllData]);

    // --- Interaction Handlers ---

    const handleQuerySubmit = async () => {
        if (!query.trim() || isLoading) return;

        setIsLoading(true);
        setError(null);
        const userQueryText = query.trim();

        const userMessage = {
            key: Date.now() + Math.random(),
            user_query: userQueryText,
            timestamp: new Date().toLocaleTimeString(),
            role: 'user'
        };

        // Optimistically update the chat window
        setCurrentChatTranscript(prev => [...prev, userMessage]);
        setQuery(''); // Clear input immediately

        try {
            const response = await sendQuery(userQueryText, selectedCourse);
            const assistantMessage = {
                key: Date.now() + Math.random(),
                model_response: response.response,
                timestamp: new Date().toLocaleTimeString(),
                role: 'model'
            };

            // Replace the optimistic user message and append the assistant message.
            setCurrentChatTranscript(prev => [...prev.slice(0, prev.length - 1), userMessage, assistantMessage]);

            // Re-fetch history to update the metadata index (new session or last message time)
            const newHistoryData = await fetchHistoryMetadata();
            newHistoryData.sort((a, b) => new Date(b.time) - new Date(a.time));
            setHistoryList(newHistoryData);

            // If we didn't have a session, assume the new chat is the latest one
            if (!selectedSession && newHistoryData.length > 0) {
                 await loadTranscript(newHistoryData[0]);
            }

        } catch (err) {
            console.error(err);
            setError('Query failed. Check API connection and backend logs.');
            // Revert optimistic update on failure
            setCurrentChatTranscript(prev => prev.slice(0, -1));
        } finally {
            setIsLoading(false);
        }
    };

    // prevent page reload
    const handleSubmit = (e) => {
        e.preventDefault();
        handleQuerySubmit();
    };

    const handleUploadSubmit = async (filePath, courseName) => {
        setIsUploading(true);
        setError(null);
        try {
            const result = await uploadFileAndProcess(filePath, courseName);

            // 5. Success: Close modal, refresh data, and show success message
            setIsUploadModalOpen(false);
            console.log("File Upload Success:", result.message);

            // **CRITICAL:** Refresh the document list to show the new course/document
            await fetchAllData();

        } catch (err) {
            console.error(err.message);
            setError(`Upload Failed: ${err.message}. Check backend logs.`);
        } finally {
            setIsUploading(false);
        }
    };

    // Dummy upload function (Replaced prompt/alert with console.log for safety)
    const handleUpload = () => {
        setIsUploadModalOpen(true);
    };

    // --- UI Components/Layout ---



    const ToggleButton = () => (
        <ButtonMotion
            scale={1}
            className="fixed top-4 left-4 p-2 bg-indigo-600 hover:bg-indigo-700 text-white rounded-full shadow-lg z-30"
            onClick={() => setIsSidebarOpen(!isSidebarOpen)}
        >
            <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d={isSidebarOpen ? "M6 18L18 6M6 6l12 12" : "M4 6h16M4 12h16M4 18h16"} />
            </svg>
        </ButtonMotion>
    );

    // --- Main Render ---

    return (
        <div className="min-h-screen bg-gray-200 flex">
            {/* Sidebar and Toggle Button */}
            <Sidebar />
            <ToggleButton />
            {/* ... Sidebar and ToggleButton ... */}

            {/* 7. Render the Upload Modal */}
            <UploadModal
                isOpen={isUploadModalOpen}
                onClose={() => setIsUploadModalOpen(false)}
                onUploadSubmit={handleUploadSubmit}
                isLoading={isUploading}
            />
            {/* Main Chat Area */}
            <main
                className={`grow transition-all duration-300 flex flex-col ${isSidebarOpen ? 'md:ml-72' : 'md:ml-0'}`}
            >

                {/* Header/Controls */}
                <div className="p-4 md:p-6 bg-white shadow-md border-b border-gray-200 sticky top-0 z-10">
                    <SlideRender direction="up" delay={0.1}>
                        <h1 className="text-xl md:text-2xl font-bold text-gray-900 flex items-center">
                            <HemisLogo />
                            <span className="text-indigo-600">Chat Interface</span>
                            <span className="text-sm text-gray-400 ml-3 hidden sm:inline">
                                Session: {selectedSession?.name || 'New Chat'}
                            </span>
                            {/* <p>{JSON.stringify(currentChatTranscript)}</p> */}
                        </h1>
                    </SlideRender>

                    <SlideRender direction="up" delay={0.2} className="flex flex-col sm:flex-row items-start sm:items-center space-y-2 sm:space-y-0 sm:space-x-4 mt-4">
                        {/* Course Filter Dropdown */}
                        <div className="flex items-center space-x-2">
                            <label htmlFor="course-select" className="text-sm font-medium text-gray-600">Filter:</label>
                              {/* ⭐ RESTORE THE SELECT ELEMENT ⭐ */}
                              <select
                                  id="course-select"
                                  value={selectedCourse || ''}
                                  onChange={(e) => setSelectedCourse(e.target.value)}
                                  className="p-2 border border-gray-300 rounded-lg shadow-sm focus:ring-indigo-500 focus:border-indigo-500 text-sm"
                              >
                                  <option value="">(No Filter)</option>

                                  {documents.map(course => (
                                      <option key={course} value={course}>{course}</option>
                                  ))}
                              </select>
                        </div>

                        {/* File Upload Button */}
                        <ButtonMotion
                            scale={1}
                            onClick={handleUpload}
                            className="bg-green-500 hover:bg-green-600 text-white font-medium py-2 px-4 rounded-lg text-sm shadow-md"
                        >
                            <span className="flex items-center">
                                <svg className="w-4 h-4 mr-1" fill="currentColor" viewBox="0 0 20 20"><path d="M16.707 10.293a1 1 0 010 1.414l-3 3a1 1 0 01-1.414-1.414L13.586 11H5a1 1 0 010-2h8.586l-1.293-1.293a1 1 0 011.414-1.414l3 3z" /></svg>
                                Upload File
                            </span>
                        </ButtonMotion>
                    </SlideRender>
                </div>

                {/* Chat Display */}
                <div className="grow p-4 md:p-6 overflow-y-auto bg-gray-50 flex flex-col space-y-4">
                    {isLoading && currentChatTranscript.length === 0 && (
                         <div className="text-center text-indigo-500">Loading chat history...</div>
                    )}
                    {error && (
                         <div className="p-3 bg-red-100 border border-red-400 text-red-700 rounded-lg text-center">{error}</div>
                    )}


                      {currentChatTranscript.map((message, index) => (
                          <SlideRender key={message.key || index} direction={message.role === 'user' ? 'right' : 'left'} delay={0.05}>
                              <div className={`flex ${message.role === 'user' ? 'justify-end' : 'justify-start'}`}>
                                  <div className={`max-w-[80%] md:max-w-[60%] p-3 rounded-xl shadow-md whitespace-pre-wrap ${
                                      message.role === 'user'
                                          ? 'bg-indigo-600 text-white rounded-br-none'
                                          : 'bg-white text-gray-800 rounded-tl-none border border-gray-200'
                                  }`}>
                                      {/* ✅ NEW LOGIC: Use the standardized 'content' field */}
                                      <p className="font-medium text-sm md:text-base">
                                          {message.content}
                                      </p>
                                      <span className="block text-xs mt-1 opacity-70">
                                          {message.timestamp}
                                      </span>
                                  </div>
                              </div>
                          </SlideRender>
                      ))}

                </div>

                {/* Input Area - WRAPPED IN FORM FOR STABILITY (FIXES RELOAD) */}
                <div className="p-4 bg-white border-t border-gray-200 sticky bottom-0">
                    <form onSubmit={handleSubmit} className="flex space-x-3 items-end">
                        <textarea
                            value={query}
                            onChange={(e) => setQuery(e.target.value)}
                            // handleKeyPress removed, form onSubmit handles Enter
                            placeholder="Ask your question here..."
                            rows="3"
                            className="grow p-3 border border-gray-300 rounded-xl focus:ring-indigo-500 focus:border-indigo-500 resize-none"
                            disabled={isLoading}
                        />
                        <ButtonMotion
                            scale={1}
                        >
                            <button
                                type="submit" // Triggers the form's onSubmit handler
                                className={`bg-indigo-600 hover:bg-indigo-700 text-white font-bold py-3 px-6 rounded-xl shadow-lg transition-opacity ${
                                    isLoading ? 'opacity-50 cursor-not-allowed' : ''
                                }`}
                                disabled={isLoading}
                            >
                                {isLoading ? (
                                    <svg className="animate-spin h-5 w-5 text-white" viewBox="0 0 24 24"><circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle><path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path></svg>
                                ) : (
                                    "Send"
                                )}
                            </button>
                        </ButtonMotion>
                    </form>
                </div>

            </main>
        </div>
    );
};

export default App;
