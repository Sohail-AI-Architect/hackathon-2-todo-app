import Link from 'next/link';

export default function Home() {
  return (
    <div className="flex flex-col items-center justify-center py-16">
      <div className="text-center space-y-8 max-w-3xl">
        {/* Hero Section */}
        <div className="space-y-4">
          <h1 className="text-6xl font-bold tracking-tight text-gray-900">
            Manage Your Tasks
            <span className="block text-blue-600 mt-2">Effortlessly</span>
          </h1>
          <p className="text-2xl text-gray-600 max-w-2xl mx-auto">
            A simple, secure task management application to help you stay organized and productive.
          </p>
        </div>

        {/* CTA Buttons */}
        <div className="flex gap-4 justify-center pt-8">
          <Link
            href="/login"
            className="btn-primary text-lg px-10 py-4 shadow-lg hover:shadow-xl transform hover:-translate-y-0.5 transition-all duration-200"
          >
            Sign In
          </Link>
          <Link
            href="/signup"
            className="btn-secondary text-lg px-10 py-4 shadow-lg hover:shadow-xl transform hover:-translate-y-0.5 transition-all duration-200"
          >
            Get Started
          </Link>
        </div>

        {/* Features Grid */}
        <div className="mt-16 pt-12 border-t border-gray-200">
          <h2 className="text-3xl font-semibold text-gray-800 mb-8">
            Why Choose Todo App?
          </h2>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
            <div className="card hover:shadow-lg transition-shadow duration-200">
              <div className="text-blue-600 text-4xl mb-3">✓</div>
              <h3 className="font-semibold text-gray-900 mb-2 text-lg">Create Tasks</h3>
              <p className="text-gray-600">
                Quickly add new tasks with titles and descriptions
              </p>
            </div>
            <div className="card hover:shadow-lg transition-shadow duration-200">
              <div className="text-green-600 text-4xl mb-3">📋</div>
              <h3 className="font-semibold text-gray-900 mb-2 text-lg">Stay Organized</h3>
              <p className="text-gray-600">
                Keep track of all your tasks in one centralized place
              </p>
            </div>
            <div className="card hover:shadow-lg transition-shadow duration-200">
              <div className="text-purple-600 text-4xl mb-3">✏️</div>
              <h3 className="font-semibold text-gray-900 mb-2 text-lg">Edit & Delete</h3>
              <p className="text-gray-600">
                Update or remove tasks as your priorities change
              </p>
            </div>
            <div className="card hover:shadow-lg transition-shadow duration-200">
              <div className="text-red-600 text-4xl mb-3">🔒</div>
              <h3 className="font-semibold text-gray-900 mb-2 text-lg">Secure & Private</h3>
              <p className="text-gray-600">
                Your tasks are protected with JWT authentication
              </p>
            </div>
          </div>
        </div>

        {/* Quick Start Guide */}
        <div className="mt-16 bg-white rounded-xl shadow-md p-8 border border-gray-200">
          <h3 className="text-2xl font-semibold text-gray-800 mb-6">
            How It Works
          </h3>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            <div className="text-center">
              <div className="w-12 h-12 bg-blue-600 text-white rounded-full flex items-center justify-center text-xl font-bold mx-auto mb-3">
                1
              </div>
              <h4 className="font-medium text-gray-900 mb-2">Sign Up</h4>
              <p className="text-gray-600">Create your free account in seconds</p>
            </div>
            <div className="text-center">
              <div className="w-12 h-12 bg-green-600 text-white rounded-full flex items-center justify-center text-xl font-bold mx-auto mb-3">
                2
              </div>
              <h4 className="font-medium text-gray-900 mb-2">Add Tasks</h4>
              <p className="text-gray-600">Start adding your tasks and stay organized</p>
            </div>
            <div className="text-center">
              <div className="w-12 h-12 bg-purple-600 text-white rounded-full flex items-center justify-center text-xl font-bold mx-auto mb-3">
                3
              </div>
              <h4 className="font-medium text-gray-900 mb-2">Stay Productive</h4>
              <p className="text-gray-600">Track progress and accomplish more</p>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
