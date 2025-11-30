import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { useAuth } from '../contexts/AuthContext';
import Layout from '../components/Layout';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/card';
import { Button } from '../components/ui/button';
import { CheckCircle, Calendar, BookOpen, AlertCircle } from 'lucide-react';
import { toast } from 'sonner';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const StudentDashboard = () => {
  const { getAuthHeaders, user } = useAuth();
  const [assignments, setAssignments] = useState([]);
  const [grades, setGrades] = useState([]);
  const [schedule, setSchedule] = useState([]);
  const [notifications, setNotifications] = useState([]);
  const [submissions, setSubmissions] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    try {
      if (user.class_id) {
        const assignmentsRes = await axios.get(`${API}/assignments/class/${user.class_id}`, {
          headers: getAuthHeaders()
        });
        setAssignments(assignmentsRes.data);

        const scheduleRes = await axios.get(`${API}/schedule/class/${user.class_id}`, {
          headers: getAuthHeaders()
        });
        setSchedule(scheduleRes.data);
      }
      
      const gradesRes = await axios.get(`${API}/grades/student/${user.id}`, {
        headers: getAuthHeaders()
      });
      setGrades(gradesRes.data);

      const notificationsRes = await axios.get(`${API}/notifications/user/${user.id}`, {
        headers: getAuthHeaders()
      });
      setNotifications(notificationsRes.data);

      const submissionsRes = await axios.get(`${API}/student/${user.id}/dashboard`, {
        headers: getAuthHeaders()
      });
      if (submissionsRes.data) {
        setSubmissions(submissionsRes.data.assignments || []);
      }
    } catch (error) {
      toast.error('فشل تحميل البيانات');
    } finally {
      setLoading(false);
    }
  };

  const isAssignmentSubmitted = (assignmentId) => {
    return submissions.completed >= 0; // Simplified check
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
          <p className="text-slate-600">بوابتي للتعلم</p>
        </div>

        {/* Today's Tasks */}
        <Card className="border shadow-sm">
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <CheckCircle className="text-indigo-700" size={24} />
              قائمتي اليوم
            </CardTitle>
          </CardHeader>
          <CardContent>
            {assignments.length > 0 ? (
              <div className="space-y-3">
                {assignments.slice(0, 5).map((assignment) => (
                  <div
                    key={assignment.id}
                    data-testid={`assignment-${assignment.title}`}
                    className="flex items-center justify-between p-4 bg-slate-50 rounded-lg hover:bg-slate-100 transition-colors"
                  >
                    <div className="flex items-center gap-3">
                      <BookOpen className="text-indigo-700" size={20} />
                      <div>
                        <p className="font-semibold text-slate-900">{assignment.title}</p>
                        <p className="text-sm text-slate-600">الموعد النهائي: {assignment.due_date}</p>
                      </div>
                    </div>
                    <Button
                      data-testid={`submit-${assignment.title}`}
                      size="sm"
                      className="bg-indigo-700 hover:bg-indigo-800"
                    >
                      تسليم
                    </Button>
                  </div>
                ))}
              </div>
            ) : (
              <div className="text-center py-8">
                <AlertCircle className="mx-auto text-slate-400 mb-2" size={48} />
                <p className="text-slate-500">لا توجد واجبات معلقة</p>
              </div>
            )}
          </CardContent>
        </Card>

        {/* Grades */}
        <Card className="border shadow-sm">
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <BookOpen className="text-green-600" size={24} />
              درجاتي
            </CardTitle>
          </CardHeader>
          <CardContent>
            {grades.length > 0 ? (
              <div className="space-y-3">
                {grades.map((grade) => (
                  <div
                    key={grade.id}
                    data-testid={`grade-${grade.assignment_name}`}
                    className="flex items-center justify-between p-4 bg-slate-50 rounded-lg"
                  >
                    <div>
                      <p className="font-semibold text-slate-900">{grade.assignment_name}</p>
                      <p className="text-sm text-slate-600">{grade.date}</p>
                    </div>
                    <div className="text-left">
                      <p className="text-2xl font-bold text-indigo-700">{grade.score}/{grade.max_score}</p>
                      <p className="text-sm text-slate-500">{Math.round((grade.score / grade.max_score) * 100)}%</p>
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <div className="text-center py-8">
                <AlertCircle className="mx-auto text-slate-400 mb-2" size={48} />
                <p className="text-slate-500">لا توجد درجات مسجلة</p>
              </div>
            )}
          </CardContent>
        </Card>

        {/* Schedule */}
        <Card className="border shadow-sm">
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <Calendar className="text-purple-600" size={24} />
              جدول الحصص
            </CardTitle>
          </CardHeader>
          <CardContent>
            {schedule.length > 0 ? (
              <div className="space-y-2">
                {schedule.map((item) => (
                  <div
                    key={item.id}
                    data-testid={`schedule-${item.day_of_week}`}
                    className="flex items-center justify-between p-3 bg-slate-50 rounded-lg"
                  >
                    <div>
                      <p className="font-semibold text-slate-900">{item.day_of_week}</p>
                      <p className="text-sm text-slate-600">{item.start_time} - {item.end_time}</p>
                    </div>
                    <BookOpen className="text-purple-600" size={20} />
                  </div>
                ))}
              </div>
            ) : (
              <div className="text-center py-8">
                <AlertCircle className="mx-auto text-slate-400 mb-2" size={48} />
                <p className="text-slate-500">لا يوجد جدول حصص</p>
              </div>
            )}
          </CardContent>
        </Card>

        {/* Notifications */}
        <Card className="border shadow-sm">
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <AlertCircle className="text-orange-600" size={24} />
              الإشعارات اليومية
            </CardTitle>
          </CardHeader>
          <CardContent>
            {notifications.length > 0 ? (
              <div className="space-y-2">
                {notifications.slice(0, 5).map((notif) => (
                  <div
                    key={notif.id}
                    data-testid={`notification-${notif.id}`}
                    className={`p-3 rounded-lg border ${notif.is_read ? 'bg-slate-50' : 'bg-blue-50 border-blue-200'}`}
                  >
                    <p className="font-semibold text-slate-900 text-sm">{notif.title}</p>
                    <p className="text-xs text-slate-600 mt-1">{notif.message}</p>
                  </div>
                ))}
              </div>
            ) : (
              <div className="text-center py-8">
                <CheckCircle className="mx-auto text-green-400 mb-2" size={48} />
                <p className="text-slate-500">لا توجد إشعارات جديدة</p>
              </div>
            )}
          </CardContent>
        </Card>

        {/* Student Profile Summary */}
        <Card className="border-2 border-indigo-200 bg-indigo-50">
          <CardHeader>
            <CardTitle className="flex items-center gap-2 text-indigo-900">
              <BookOpen size={24} />
              ملف الطالب
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-3">
              <div className="flex justify-between items-center p-3 bg-white rounded-lg">
                <span className="text-slate-700">الاسم الكامل</span>
                <span className="font-bold text-slate-900">{user.full_name}</span>
              </div>
              <div className="flex justify-between items-center p-3 bg-white rounded-lg">
                <span className="text-slate-700">البريد الإلكتروني</span>
                <span className="font-bold text-slate-900">{user.email}</span>
              </div>
              <div className="flex justify-between items-center p-3 bg-white rounded-lg">
                <span className="text-slate-700">عدد الدرجات</span>
                <span className="font-bold text-indigo-700">{grades.length}</span>
              </div>
              <div className="flex justify-between items-center p-3 bg-white rounded-lg">
                <span className="text-slate-700">المعدل</span>
                <span className="font-bold text-indigo-700">
                  {grades.length > 0
                    ? Math.round((grades.reduce((acc, g) => acc + (g.score / g.max_score * 100), 0) / grades.length))
                    : 0}%
                </span>
              </div>
            </div>
          </CardContent>
        </Card>

        {/* Class Leader Section */}
        {user?.is_class_leader && (
          <Card className="border-2 border-indigo-700 bg-indigo-50">
            <CardHeader>
              <CardTitle className="flex items-center gap-2 text-indigo-700">
                <Calendar size={24} />
                مهام رئيس الفصل
              </CardTitle>
            </CardHeader>
            <CardContent>
              <p className="text-slate-700 mb-4">لديك صلاحية تسجيل الحضور المبدئي للفصل</p>
              <Button
                data-testid="class-leader-attendance-button"
                className="bg-indigo-700 hover:bg-indigo-800"
              >
                تسجيل الحضور
              </Button>
            </CardContent>
          </Card>
        )}
      </div>
    </Layout>
  );
};

export default StudentDashboard;