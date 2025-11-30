import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { useAuth } from '../contexts/AuthContext';
import Layout from '../components/Layout';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/card';
import { Progress } from '../components/ui/progress';
import { Button } from '../components/ui/button';
import { Badge } from '../components/ui/badge';
import { LineChart, Line, XAxis, YAxis, Tooltip, ResponsiveContainer, BarChart, Bar } from 'recharts';
import { User, Calendar, BookOpen, DollarSign, TrendingUp, AlertCircle, CheckCircle, Download, Activity, AlertTriangle } from 'lucide-react';
import { toast } from 'sonner';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const ParentDashboard = () => {
  const { getAuthHeaders, user } = useAuth();
  const [children, setChildren] = useState([]);
  const [selectedChild, setSelectedChild] = useState(null);
  const [dashboard, setDashboard] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchChildren();
  }, []);

  useEffect(() => {
    if (selectedChild) {
      fetchDashboard(selectedChild.id);
    }
  }, [selectedChild]);

  const fetchChildren = async () => {
    try {
      const response = await axios.get(`${API}/parent/${user.id}/children`, {
        headers: getAuthHeaders()
      });
      setChildren(response.data);
      if (response.data.length > 0) {
        setSelectedChild(response.data[0]);
      }
    } catch (error) {
      toast.error('فشل تحميل بيانات الأبناء');
    }
  };

  const fetchDashboard = async (studentId) => {
    setLoading(true);
    try {
      const response = await axios.get(`${API}/student/${studentId}/dashboard`, {
        headers: getAuthHeaders()
      });
      setDashboard(response.data);
    } catch (error) {
      toast.error('فشل تحميل لوحة التحكم');
    } finally {
      setLoading(false);
    }
  };

  const getStatusIcon = (color) => {
    if (color === 'green') return <CheckCircle className="text-green-500" size={48} />;
    if (color === 'blue') return <TrendingUp className="text-blue-500" size={48} />;
    if (color === 'orange') return <AlertCircle className="text-orange-500" size={48} />;
    return <AlertCircle className="text-red-500" size={48} />;
  };

  if (loading && !dashboard) {
    return (
      <Layout>
        <div className="flex items-center justify-center h-64">
          <div className="text-center">
            <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-indigo-700 mx-auto"></div>
            <p className="mt-4 text-slate-600">جاري التحميل...</p>
          </div>
        </div>
      </Layout>
    );
  }

  return (
    <Layout>
      <div className="space-y-6">
        {/* Header */}
        <div>
          <h1 className="text-3xl md:text-4xl font-bold text-slate-900 mb-2">مرحباً {user?.full_name}</h1>
          <p className="text-slate-600">تابع أداء أبنائك ومسيرتهم التعليمية</p>
        </div>

        {/* Children Selector */}
        {children.length > 1 && (
          <div className="flex gap-4 overflow-x-auto pb-2">
            {children.map((child) => (
              <button
                key={child.id}
                data-testid={`child-selector-${child.full_name}`}
                onClick={() => setSelectedChild(child)}
                className={`flex items-center gap-2 px-4 py-3 rounded-lg border-2 transition-all whitespace-nowrap ${
                  selectedChild?.id === child.id
                    ? 'border-indigo-700 bg-indigo-50 text-indigo-700'
                    : 'border-slate-200 bg-white hover:border-slate-300'
                }`}
              >
                <User size={20} />
                <span className="font-medium">{child.full_name}</span>
              </button>
            ))}
          </div>
        )}

        {dashboard && (
          <>
            {/* Student Status Indicator */}
            <Card className="border-2 shadow-md">
              <CardContent className="p-8">
                <div className="flex flex-col md:flex-row items-center justify-between gap-6">
                  <div className="flex items-center gap-6">
                    {getStatusIcon(dashboard.status.color)}
                    <div>
                      <h2 className="text-2xl font-bold text-slate-900 mb-1">حالة الطالب</h2>
                      <p className="text-3xl font-bold" style={{ color: dashboard.status.color === 'green' ? '#10b981' : dashboard.status.color === 'blue' ? '#3b82f6' : dashboard.status.color === 'orange' ? '#f59e0b' : '#ef4444' }}>
                        {dashboard.status.label}
                      </p>
                    </div>
                  </div>
                  <div className="text-center md:text-left">
                    <p className="text-sm text-slate-500">الطالب</p>
                    <p className="text-xl font-bold text-slate-900">{selectedChild?.full_name}</p>
                  </div>
                </div>
              </CardContent>
            </Card>

            {/* Monthly Performance Chart */}
            {dashboard.academic.monthly_performance && dashboard.academic.monthly_performance.length > 0 && (
              <Card className="border shadow-sm">
                <CardHeader>
                  <CardTitle className="flex items-center gap-2">
                    <Activity className="text-indigo-700" size={24} />
                    مخطط تطور الأداء الشهري
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="h-64">
                    <ResponsiveContainer width="100%" height="100%">
                      <LineChart data={dashboard.academic.monthly_performance}>
                        <XAxis dataKey="month" tick={{ fontSize: 11 }} />
                        <YAxis domain={[0, 100]} tick={{ fontSize: 11 }} />
                        <Tooltip />
                        <Line type="monotone" dataKey="average" stroke="#4338ca" strokeWidth={3} dot={{ r: 5 }} />
                      </LineChart>
                    </ResponsiveContainer>
                  </div>
                </CardContent>
              </Card>
            )}

            {/* Class Comparison */}
            {dashboard.class_comparison && (
              <Card className="border shadow-sm">
                <CardHeader>
                  <CardTitle className="flex items-center gap-2">
                    <TrendingUp className="text-purple-600" size={24} />
                    مقارنة مع مستوى الفصل
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="space-y-4">
                    <div className="flex justify-between items-center p-4 bg-indigo-50 rounded-lg">
                      <span className="text-slate-700 font-medium">معدل الطالب</span>
                      <span className="text-2xl font-bold text-indigo-700">{dashboard.class_comparison.student_average}%</span>
                    </div>
                    <div className="flex justify-between items-center p-4 bg-slate-100 rounded-lg">
                      <span className="text-slate-700 font-medium">معدل الفصل</span>
                      <span className="text-2xl font-bold text-slate-700">{dashboard.class_comparison.class_average}%</span>
                    </div>
                    <div className={`flex justify-between items-center p-4 rounded-lg ${dashboard.class_comparison.difference >= 0 ? 'bg-green-50' : 'bg-red-50'}`}>
                      <span className="text-slate-700 font-medium">الفرق</span>
                      <span className={`text-2xl font-bold ${dashboard.class_comparison.difference >= 0 ? 'text-green-600' : 'text-red-600'}`}>
                        {dashboard.class_comparison.difference > 0 ? '+' : ''}{dashboard.class_comparison.difference}%
                      </span>
                    </div>
                  </div>
                </CardContent>
              </Card>
            )}

            {/* Three Main Cards */}
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
              {/* Academic Performance */}
              <Card className="border shadow-sm hover:shadow-md transition-shadow">
                <CardHeader>
                  <CardTitle className="flex items-center gap-2">
                    <BookOpen className="text-indigo-700" size={24} />
                    الأداء الأكاديمي
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="text-center mb-4">
                    <p className="text-4xl font-bold text-indigo-700">{dashboard.academic.average_grade}%</p>
                    <p className="text-sm text-slate-500 mt-1">المتوسط العام</p>
                  </div>
                  <div className="h-32">
                    <ResponsiveContainer width="100%" height="100%">
                      <LineChart data={dashboard.academic.grades.slice(-5).map((g, i) => ({ name: `الدرجة ${i+1}`, value: (g.score / g.max_score) * 100 }))}>
                        <XAxis dataKey="name" tick={{ fontSize: 12 }} />
                        <YAxis domain={[0, 100]} tick={{ fontSize: 12 }} />
                        <Tooltip />
                        <Line type="monotone" dataKey="value" stroke="#4338ca" strokeWidth={2} />
                      </LineChart>
                    </ResponsiveContainer>
                  </div>
                </CardContent>
              </Card>

              {/* Attendance */}
              <Card className="border shadow-sm hover:shadow-md transition-shadow">
                <CardHeader>
                  <CardTitle className="flex items-center gap-2">
                    <Calendar className="text-green-600" size={24} />
                    الحضور والالتزام
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="text-center mb-4">
                    <p className="text-4xl font-bold text-green-600">{dashboard.attendance.percentage}%</p>
                    <p className="text-sm text-slate-500 mt-1">نسبة الحضور</p>
                  </div>
                  <div className="space-y-3">
                    <div className="flex justify-between items-center">
                      <span className="text-sm text-slate-600">أيام الغياب</span>
                      <span className="text-lg font-bold text-slate-900">{dashboard.attendance.absent}</span>
                    </div>
                    <div className="flex justify-between items-center">
                      <span className="text-sm text-slate-600">مرات التأخير</span>
                      <span className="text-lg font-bold text-slate-900">{dashboard.attendance.late}</span>
                    </div>
                  </div>
                </CardContent>
              </Card>

              {/* Assignments */}
              <Card className="border shadow-sm hover:shadow-md transition-shadow">
                <CardHeader>
                  <CardTitle className="flex items-center gap-2">
                    <CheckCircle className="text-blue-600" size={24} />
                    الواجبات
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="text-center mb-4">
                    <p className="text-4xl font-bold text-blue-600">{dashboard.assignments.completion_rate}%</p>
                    <p className="text-sm text-slate-500 mt-1">نسبة الإنجاز</p>
                  </div>
                  <div className="space-y-3">
                    <div>
                      <div className="flex justify-between text-sm mb-2">
                        <span className="text-slate-600">الواجبات المكتملة</span>
                        <span className="font-bold">{dashboard.assignments.completed} / {dashboard.assignments.total}</span>
                      </div>
                      <Progress value={dashboard.assignments.completion_rate} className="h-3" />
                    </div>
                  </div>
                </CardContent>
              </Card>
            </div>
          </>
        )}
      </div>
    </Layout>
  );
};

export default ParentDashboard;