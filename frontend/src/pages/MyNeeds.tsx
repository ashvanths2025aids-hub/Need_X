import { Link } from 'react-router-dom';

export default function MyNeeds() {
  return (
    <div className="max-w-7xl mx-auto px-4 py-8">
      <div className="flex justify-between items-center mb-8">
        <h1 className="text-3xl font-bold text-gray-900">My Needs</h1>
        <Link
          to="/create-need"
          className="bg-indigo-600 text-white px-4 py-2 rounded-lg hover:bg-indigo-700"
        >
          Create New Need
        </Link>
      </div>
      
      <div className="bg-white p-12 rounded-lg border border-gray-200 text-center">
        <div className="text-6xl mb-4">🎯</div>
        <h2 className="text-xl font-semibold text-gray-900 mb-2">No needs created yet</h2>
        <p className="text-gray-600 mb-6">Tell us what you need and we'll help you find it</p>
        <Link
          to="/create-need"
          className="inline-block bg-indigo-600 text-white px-6 py-2 rounded-lg hover:bg-indigo-700"
        >
          Create Your First Need
        </Link>
      </div>
    </div>
  );
}
