import { Link } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';

export default function Dashboard() {
  const { user } = useAuth();

  return (
    <div className="max-w-7xl mx-auto px-4 py-8">
      <h1 className="text-3xl font-bold text-gray-900 mb-8">Welcome, {user?.full_name || 'User'}</h1>
      
      <div className="grid md:grid-cols-3 gap-6 mb-8">
        <div className="bg-white p-6 rounded-lg shadow-sm border border-gray-200">
          <h2 className="text-lg font-semibold text-gray-900 mb-2">My Assets</h2>
          <p className="text-gray-600 text-sm mb-4">Manage your listed assets</p>
          <Link to="/my-assets" className="text-indigo-600 hover:text-indigo-700 font-medium">
            View Assets →
          </Link>
        </div>
        
        <div className="bg-white p-6 rounded-lg shadow-sm border border-gray-200">
          <h2 className="text-lg font-semibold text-gray-900 mb-2">My Needs</h2>
          <p className="text-gray-600 text-sm mb-4">Track your need requests</p>
          <Link to="/my-needs" className="text-indigo-600 hover:text-indigo-700 font-medium">
            View Needs →
          </Link>
        </div>
        
        <div className="bg-white p-6 rounded-lg shadow-sm border border-gray-200">
          <h2 className="text-lg font-semibold text-gray-900 mb-2">Browse</h2>
          <p className="text-gray-600 text-sm mb-4">Discover available assets</p>
          <Link to="/browse" className="text-indigo-600 hover:text-indigo-700 font-medium">
            Browse Assets →
          </Link>
        </div>
      </div>

      <div className="grid md:grid-cols-2 gap-6">
        <div className="bg-white p-6 rounded-lg shadow-sm border border-gray-200">
          <h2 className="text-lg font-semibold text-gray-900 mb-4">Quick Actions</h2>
          <div className="space-y-3">
            <Link
              to="/create-need"
              className="block w-full text-center bg-indigo-600 text-white py-2 px-4 rounded-lg hover:bg-indigo-700"
            >
              Create New Need
            </Link>
            <Link
              to="/create-asset"
              className="block w-full text-center bg-green-600 text-white py-2 px-4 rounded-lg hover:bg-green-700"
            >
              List New Asset
            </Link>
          </div>
        </div>

        <div className="bg-white p-6 rounded-lg shadow-sm border border-gray-200">
          <h2 className="text-lg font-semibold text-gray-900 mb-4">Account Info</h2>
          <div className="space-y-2 text-sm text-gray-600">
            <p><span className="font-medium">Email:</span> {user?.email}</p>
            <p><span className="font-medium">Phone:</span> {user?.phone}</p>
            <p><span className="font-medium">Location:</span> {user?.location}</p>
          </div>
        </div>
      </div>
    </div>
  );
}
