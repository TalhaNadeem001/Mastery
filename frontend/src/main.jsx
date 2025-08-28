import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { BrowserRouter, Routes, Route } from "react-router-dom";
import '@xyflow/react/dist/style.css';
import TreePage from "./pages/TreePage";
import './index.css'
import App from './App.jsx'

createRoot(document.getElementById('root')).render(
  <BrowserRouter>
      <Routes>
        <Route path="/" element={<App />} />
        <Route path="/study" element={<TreePage />} />
        <Route path="*" element={<h1>404 Not Found</h1>} />
      </Routes>
  </BrowserRouter>
)
