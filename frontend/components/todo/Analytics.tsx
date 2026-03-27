'use client';

import { Task } from '@/lib/api';
import { BarChart, Bar, PieChart, Pie, Cell, ResponsiveContainer, XAxis, YAxis, Tooltip, Legend } from 'recharts';

/**
 * Analytics Component
 *
 * Displays progress analytics with beautiful charts.
 * Features:
 * - Bar chart showing Pending vs Completed tasks
 * - Pie chart showing completion percentage
 * - Modern glassmorphism styling
 * - Responsive design
 */

interface AnalyticsProps {
  tasks: Task[];
}

const COLORS = {
  pending: '#3b82f6',    // Blue-500
  completed: '#10b981',  // Emerald-500
};

export default function Analytics({ tasks }: AnalyticsProps) {
  // Calculate statistics
  const total = tasks.length;
  const completed = tasks.filter(t => t.completed).length;
  const pending = total - completed;
  const completionRate = total > 0 ? Math.round((completed / total) * 100) : 0;

  // Data for Bar Chart
  const barData = [
    { name: 'Pending', count: pending, fill: COLORS.pending },
    { name: 'Completed', count: completed, fill: COLORS.completed },
  ];

  // Data for Pie Chart
  const pieData = [
    { name: 'Completed', value: completed },
    { name: 'Pending', value: pending },
  ];

  // Don't show analytics if no tasks
  if (total === 0) {
    return null;
  }

  return (
    <div className="mt-8 space-y-6">
      {/* Section Header */}
      <div className="text-center">
        <h2 className="text-2xl font-bold text-gray-900">
          Progress Analytics
        </h2>
        <p className="text-gray-500 mt-1">
          Track your task completion progress
        </p>
      </div>

      {/* Charts Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {/* Bar Chart Card */}
        <div className="bg-white/80 backdrop-blur-lg rounded-2xl shadow-xl border border-slate-100 p-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">
            Task Overview
          </h3>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={barData} margin={{ top: 20, right: 30, left: 20, bottom: 5 }}>
                <XAxis 
                  dataKey="name" 
                  stroke="#64748b"
                  fontSize={12}
                  tickLine={false}
                  axisLine={false}
                />
                <YAxis 
                  stroke="#64748b"
                  fontSize={12}
                  tickLine={false}
                  axisLine={false}
                  allowDecimals={false}
                />
                <Tooltip 
                  contentStyle={{
                    backgroundColor: 'rgba(255, 255, 255, 0.95)',
                    border: '1px solid #e2e8f0',
                    borderRadius: '12px',
                    boxShadow: '0 4px 6px -1px rgba(0, 0, 0, 0.1)',
                  }}
                  cursor={{ fill: 'rgba(59, 130, 246, 0.1)' }}
                />
                <Legend />
                <Bar 
                  dataKey="count" 
                  radius={[8, 8, 0, 0]}
                  animationDuration={1000}
                >
                  {barData.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={entry.fill} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Pie Chart Card */}
        <div className="bg-white/80 backdrop-blur-lg rounded-2xl shadow-xl border border-slate-100 p-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">
            Completion Rate
          </h3>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie
                  data={pieData}
                  cx="50%"
                  cy="50%"
                  innerRadius={60}
                  outerRadius={80}
                  paddingAngle={5}
                  dataKey="value"
                  label={({ name, value }) => `${name}: ${value}`}
                  labelLine={false}
                >
                  <Cell fill={COLORS.completed} />
                  <Cell fill={COLORS.pending} />
                </Pie>
                <Tooltip 
                  contentStyle={{
                    backgroundColor: 'rgba(255, 255, 255, 0.95)',
                    border: '1px solid #e2e8f0',
                    borderRadius: '12px',
                    boxShadow: '0 4px 6px -1px rgba(0, 0, 0, 0.1)',
                  }}
                />
                <Legend />
              </PieChart>
            </ResponsiveContainer>
          </div>
          
          {/* Completion Rate Badge */}
          <div className="mt-4 text-center">
            <div className="inline-flex items-center gap-2 px-4 py-2 bg-gradient-to-r from-blue-50 to-emerald-50 rounded-full border border-slate-200">
              <span className="text-sm text-gray-600">Completion Rate:</span>
              <span className="text-lg font-bold text-transparent bg-clip-text bg-gradient-to-r from-blue-600 to-emerald-600">
                {completionRate}%
              </span>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
