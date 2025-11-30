import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import Layout from '../components/Layout';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/card';
import { Button } from '../components/ui/button';
import { Calendar, BookOpen, AlertCircle, CheckCircle, Users, ClipboardCheck } from 'lucide-react';
import { toast } from 'sonner';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const TeacherDashboard = () => {
  const { getAuthHeaders, user } = useAuth();
  const [dashboard, setDashboard] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchDashboard();
  }, []);

  const fetchDashboard = async () => {
    try {
      const response = await axios.get(`${API}/teacher/dashboard`, {
        headers: getAuthHeaders()
      });
      setDashboard(response.data);
    } catch (error) {
      toast.error('فشل تحميل لوحة التحكم');
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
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
          <p className="text-slate-600">مركز قيادة المعلم</p>
        </div>

        {/* Quick Actions */}
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <Button
            data-testid="attendance-button"
            className="h-24 flex flex-col gap-2 bg-white text-slate-700 border-2 border-slate-200 hover:border-indigo-700 hover:bg-indigo-50 hover:text-indigo-700 transition-all"
          >
            <ClipboardCheck size={24} />
            <span className="font-semibold">رصد الحضور</span>
          </Button>
          
          <Button
            data-testid="grades-button"
            className="h-24 flex flex-col gap-2 bg-white text-slate-700 border-2 border-slate-200 hover:border-green-600 hover:bg-green-50 hover:text-green-700 transition-all"
          >
            <BookOpen size={24} />
            <span className="font-semibold">إدخال الدرجات</span>
          </Button>
          
          <Button
            data-testid="assignments-button"
            className="h-24 flex flex-col gap-2 bg-white text-slate-700 border-2 border-slate-200 hover:border-blue-600 hover:bg-blue-50 hover:text-blue-700 transition-all"
          >
            <Calendar size={24} />
            <span className="font-semibold">إرسال واجب</span>
          </Button>
          
          <Button
            data-testid="messages-button"
            className="h-24 flex flex-col gap-2 bg-white text-slate-700 border-2 border-slate-200 hover:border-orange-600 hover:bg-orange-50 hover:text-orange-700 transition-all"
          >
            <Users size={24} />
            <span className="font-semibold">رسائل</span>
          </Button>
        </div>

        {/* Classes & Subjects */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <Card className="border shadow-sm">
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Users className="text-indigo-700" size={24} />
                فصولي
              </CardTitle>
            </CardHeader>
            <CardContent>
              {dashboard?.classes?.length > 0 ? (
                <div className="space-y-3">
                  {dashboard.classes.map((cls) => (
                    <div
                      key={cls.id}
                      data-testid={`class-${cls.name}`}
                      className="p-4 bg-slate-50 rounded-lg hover:bg-slate-100 transition-colors cursor-pointer"
                    >
                      <p className="font-semibold text-slate-900">{cls.name}</p>
                      <p className="text-sm text-slate-600">{cls.grade_level} - {cls.year}</p>
                    </div>
                  ))}
                </div>
              ) : (
                <p className="text-slate-500 text-center py-4">لا توجد فصول مسجلة</p>
              )}
            </CardContent>
          </Card>

          <Card className="border shadow-sm">
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <BookOpen className="text-green-600" size={24} />
                موادي
              </CardTitle>
            </CardHeader>
            <CardContent>
              {dashboard?.subjects?.length > 0 ? (
                <div className="space-y-3">
                  {dashboard.subjects.map((subject) => (
                    <div
                      key={subject.id}
                      data-testid={`subject-${subject.name}`}
                      className="p-4 bg-slate-50 rounded-lg hover:bg-slate-100 transition-colors cursor-pointer"
                    >
                      <p className="font-semibold text-slate-900">{subject.name}</p>
                    </div>
                  ))}
                </div>
              ) : (
                <p className="text-slate-500 text-center py-4">لا توجد مواد مسجلة</p>
              )}
            </CardContent>
          </Card>
        </div>

        {/* Smart Alerts */}
        <Card className="border-2 border-orange-200 bg-orange-50">
          <CardHeader>
            <CardTitle className="flex items-center gap-2 text-orange-700">
              <AlertCircle size={24} />
              تنبيهات ذكية
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-2">
              <div className="flex items-start gap-3 p-3 bg-white rounded-lg">
                <AlertCircle className="text-orange-600 mt-1" size={20} />
                <div>
                  <p className="font-semibold text-slate-900">طالب يحتاج اهتمام</p>
                  <p className="text-sm text-slate-600">سالم غاب يومين متتاليين</p>
                </div>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>
    </Layout>
  );
};

export default TeacherDashboard;