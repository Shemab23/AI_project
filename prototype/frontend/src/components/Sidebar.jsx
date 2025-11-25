import React ,{useContext} from 'react'
import { UserContext } from '../context/UserContext';
import { motion as Motion } from 'framer-motion' // motion has framer-motion in it
import HemisLogo from './logoSVG.jsx';
import { Button_motion as ButtonMotion } from '../motions/Button_motion.jsx'
import { Slide_render as SlideRender } from '../motions/Slide_render.jsx';

const Sidebar = () => {

    const {isSidebarOpen,historyList,selectedSession,setIsLoading,setError,fetchChatTranscript,setCurrentChatTranscript,setSelectedSession} = useContext(UserContext);// Metadata of the selected session

    // --- Data Fetching Logic ---
        const loadTranscript = async (sessionMetadata) => {
            setIsLoading(true);
            setError(null);
            try {
                const result = await fetchChatTranscript(sessionMetadata.name);
                setCurrentChatTranscript(result.transcript);
                setSelectedSession(sessionMetadata);
            } catch (err) {
                console.error(err);
                setError(`Failed to load session ${sessionMetadata.name}.`);
                setCurrentChatTranscript([]);
            } finally {
                setIsLoading(false);
            }
        };

    return (    <Motion.div
            initial={{ x: -300 }}
            animate={{ x: isSidebarOpen ? 0 : -300 }}
            transition={{ type: "tween", duration: 0.3 }}
            className="fixed top-0 left-0 h-screen w-72 bg-gray-900 text-white shadow-2xl z-20 flex flex-col"
        >
            <div className="p-4 bg-indigo-900 flex items-center shadow-md">
                <HemisLogo />
                <h2 className="text-xl font-extrabold tracking-wide">Hemis Assistant</h2>
            </div>

            <div className="grow p-4 overflow-y-auto space-y-4">
                <h3 className="text-sm font-semibold uppercase text-indigo-400 mb-2">Recent Chats</h3>
                {historyList.length === 0 ? (
                    <p className="text-gray-400 text-sm">No history found. Start a new chat!</p>
                ) : (
                    historyList.map((session, index) => (
                        <SlideRender key={session.name || index} direction="left" delay={0.05 * index} className="p-1">
                            <ButtonMotion
                                scale={1}
                                onClick={() => loadTranscript(session)}
                                className={`w-full text-left p-3 rounded-lg transition-colors duration-200 ${
                                    selectedSession?.name === session.name ? 'bg-indigo-700 font-bold' : 'hover:bg-gray-700 bg-gray-800'
                                }`}
                            >
                                <p className="text-sm truncate">{session.name}</p>
                                <p className="text-xs text-gray-400">{new Date(session.time).toLocaleDateString()}</p>
                            </ButtonMotion>
                        </SlideRender>
                    ))
                )}
            </div>

            <div className="p-4 border-t border-gray-800 flex justify-center">
                <ButtonMotion
                    scale={1}
                    className=" bg-red-600 hover:bg-red-700 text-white font-semibold py-2 rounded-lg px-6"
                    onClick={() => alert("Logout function placeholder.")} // Replaced alert()
                >
                    Log Out
                </ButtonMotion>
            </div>
        </Motion.div>
)};
export default Sidebar;
