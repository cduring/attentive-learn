import Main from "./components/Main";
import Header from "./components/Header";
import Loader from "./components/Loader";
import Error from "./components/Error";
import StartScreen from "./components/StartScreen";
import Question from "./components/Question";
import NextButton from "./components/NextButton";
import Progress from "./components/Progress";
import FinishScreen from "./components/FinishScreen";
import Footer from "./components/Footer";
import Timer from "./components/Timer";
import CameraModal from "./components/CameraModal";
import { useQuiz } from "./contexts/QuizContext.js";
import { useState } from "react";

export default function App() {
  const { status } = useQuiz();
  const [showCamera, setShowCamera] = useState(false);

  return (
    <div className="app">
      <Header />
      <Main>
        {status === "loading" && <Loader />}
        {status === "error" && <Error />}
        {status === "ready" && <StartScreen />}
        {status === "active" && (
          <>
            <Progress />
            <Question />
            <Footer>
              <Timer />
              <NextButton />
            </Footer>
            <div className="camera-toggle-container">
              <button
                className="camera-toggle-button"
                onClick={() => setShowCamera(true)}
              >
                📹 Open Camera Feed
              </button>
            </div>
          </>
        )}
        {status === "finished" && <FinishScreen />}
      </Main>

      <CameraModal isOpen={showCamera} onClose={() => setShowCamera(false)} />
    </div>
  );
}
