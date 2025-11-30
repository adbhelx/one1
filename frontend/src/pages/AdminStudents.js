import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { useAuth } from '../contexts/AuthContext';
import Layout from '../components/Layout';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/card';
import { Button } from '../components/ui/button';
import { Input } from '../components/ui/input';
import { Users, Plus, Trash2, Edit } from 'lucide-react';
import { toast } from 'sonner';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const AdminStudents = () => {
  const { getAuthHeaders } = useAuth();
  const [students, setStudents] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchStudents();
  }, []);

  const fetchStudents = async () => {
    try {
      const response = await axios.get(`${API}/students`, {
        headers: getAuthHeaders()
      });
      setStudents(response.data);
    } catch (error) {
      toast.error('فشل تحميل الطلاب');
    } finally {
      setLoading(false);
    }
  };

  const deleteStudent = async (studentId) => {
    if (!window.confirm('هل أنت متأكد من حذف هذا الطالب؟')) return;
    
    try {
      await axios.delete(`${API}/admin/students/${studentId}`, {
        headers: getAuthHeaders()
      });
      toast.success('تم حذف الطالب');
      fetchStudents();
    } catch (error) {
      toast.error('فشل حذف الطالب');
    }
  };

  if (loading) {
    return (
      <Layout>
        <div className="flex items-center justify-center h-64">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-indigo-700"></div>
        </div>
      </Layout>
    );
  }

  return (
    <Layout>
      <div className="space-y-6">
        <div className="flex justify-between items-center">
          <div>
            <h1 className="text-3xl font-bold text-slate-900 mb-2">إدارة الطلاب</h1>
            <p className="text-slate-600">عرض وإدارة جميع الطلاب</p>
          </div>
          <Button data-testid="add-student-button" className="bg-indigo-700 hover:bg-indigo-800 flex items-center gap-2">
            <Plus size={20} />
            إضافة طالب
          </Button>
        </div>

        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <Users size={24} />
              قائمة الطلاب ({students.length})
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-3">
              {students.map((student) => (
                <div
                  key={student.id}
                  data-testid={`student-${student.full_name}`}
                  className="flex items-center justify-between p-4 bg-slate-50 rounded-lg hover:bg-slate-100 transition-colors"
                >
                  <div className="flex-1">
                    <p className="font-semibold text-slate-900">{student.full_name}</p>
                    <p className="text-sm text-slate-600">الحالة: {student.status}</p>
                  </div>
                  <div className="flex gap-2">
                    <Button
                      data-testid={`edit-${student.full_name}`}
                      variant="outline"
                      size="sm"
                      className="text-blue-600 hover:bg-blue-50"
                    >
                      <Edit size={16} />
                    </Button>
                    <Button
                      data-testid={`delete-${student.full_name}`}
                      variant="outline"
                      size="sm"
                      onClick={() => deleteStudent(student.id)}
                      className="text-red-600 hover:bg-red-50"
                    >
                      <Trash2 size={16} />
                    </Button>
                  </div>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      </div>
    </Layout>
  );
};

export default AdminStudents;
