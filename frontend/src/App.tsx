import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import { AuthProvider } from './contexts/AuthContext';
import Navbar from './components/Navbar';
import Landing from './pages/Landing';
import HowItWorks from './pages/HowItWorks';
import Login from './pages/Login';
import Register from './pages/Register';
import Dashboard from './pages/Dashboard';
import Browse from './pages/Browse';
import MyAssets from './pages/MyAssets';
import MyNeeds from './pages/MyNeeds';
import CreateNeed from './pages/CreateNeed';
import CreateAsset from './pages/CreateAsset';

function App() {
  return (
    <AuthProvider>
      <Router>
        <div className="min-h-screen bg-gray-50">
          <Navbar />
          <Routes>
            <Route path="/" element={<Landing />} />
            <Route path="/how-it-works" element={<HowItWorks />} />
            <Route path="/login" element={<Login />} />
            <Route path="/register" element={<Register />} />
            <Route path="/dashboard" element={<Dashboard />} />
            <Route path="/browse" element={<Browse />} />
            <Route path="/my-assets" element={<MyAssets />} />
            <Route path="/my-needs" element={<MyNeeds />} />
            <Route path="/create-need" element={<CreateNeed />} />
            <Route path="/create-asset" element={<CreateAsset />} />
          </Routes>
        </div>
      </Router>
    </AuthProvider>
  );
}

export default App;
