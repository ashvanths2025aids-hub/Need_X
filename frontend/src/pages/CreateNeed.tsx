import { useState } from 'react';
import { useNavigate } from 'react-router-dom';

export default function CreateNeed() {
  const navigate = useNavigate();
  const [description, setDescription] = useState('');
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    // TODO: Implement API call
    setTimeout(() => {
      setLoading(false);
      navigate('/my-needs');
    }, 1000);
  };

  return (
    <div className="max-w-2xl mx-auto px-4 py-8">
      <h1 className="text-3xl font-bold text-gray-900 mb-8">Tell Us What You Need</h1>
      
      <form onSubmit={handleSubmit} className="bg-white p-6 rounded-lg shadow-sm border border-gray-200">
        <div className="mb-6">
          <label htmlFor="description" className="block text-sm font-medium text-gray-700 mb-2">
            Describe your need
          </label>
          <textarea
            id="description"
            value={description}
            onChange={(e) => setDescription(e.target.value)}
            rows={6}
            className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-indigo-500"
            placeholder="E.g., I need a projector for a presentation tomorrow evening in Mumbai, budget under ₹2000"
            required
          />
          <p className="mt-2 text-sm text-gray-500">
            Our AI will extract requirements and recommend the best access method
          </p>
        </div>

        <button
          type="submit"
          disabled={loading || !description.trim()}
          className="w-full bg-indigo-600 text-white py-3 rounded-lg hover:bg-indigo-700 disabled:opacity-50 disabled:cursor-not-allowed"
        >
          {loading ? 'Analyzing...' : 'Analyze My Need'}
        </button>
      </form>
    </div>
  );
}
