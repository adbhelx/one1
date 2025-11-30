import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { useAuth } from '../contexts/AuthContext';
import Layout from '../components/Layout';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/card';
import { Button } from '../components/ui/button';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '../components/ui/select';
import { CheckCircle, XCircle, Clock, Save } from 'lucide-react';
import { toast } from 'sonner';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const TeacherAttendance = () => {
  const { getAuthHeaders, user } = useAuth();
  const [classes, setClasses] = useState([]);
  const [selectedClass, setSelectedClass] = useState(null);
  const [students, setStudents] = useState([]);
  const [subjects, setSubjects] = useState([]);
  const [selectedSubject, setSelectedSubject] = useState(null);
  const [selectedDate, setSelectedDate] = useState(new Date().toISOString().split('T')[0]);
  const [attendance, setAttendance] = useState({});
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    fetchTeacherData();
  }, []);

  const fetchTeacherData = async () => {
    try {
      const response = await axios.get(`${API}/teacher/dashboard`, {
        headers: getAuthHeaders()
      });
      setClasses(response.data.classes || []);
      setSubjects(response.data.subjects || []);
      if (response.data.classes && response.data.classes.length > 0) {
        setSelectedClass(response.data.classes[0]);
      }
      if (response.data.subjects && response.data.subjects.length > 0) {
        setSelectedSubject(response.data.subjects[0]);
      }
    } catch (error) {
      toast.error('فشل تحميل البيانات');
    }
  };

  useEffect(() => {
    if (selectedClass) {
      fetchStudents();
    }
  }, [selectedClass]);

  const fetchStudents = async () => {
    try {
      const response = await axios.get(`${API}/teacher/students`, {
        headers: getAuthHeaders()
      });
      const classStudents = response.data.filter(s => s.class_id === selectedClass.id);
      setStudents(classStudents);
      
      // Initialize attendance state
      const initialAttendance = {};
      classStudents.forEach(student => {
        initialAttendance[student.id] = 'present';
      });
      setAttendance(initialAttendance);
    } catch (error) {
      toast.error('فشل تحميل الطلاب');
    }
  };

  const handleAttendanceChange = (studentId, status) => {
    setAttendance(prev => ({
      ...prev,
      [studentId]: status
    }));
  };

  const saveAttendance = async () => {
    if (!selectedSubject) {
      toast.error('الرجاء اختيار المادة');
      return;
    }

    setLoading(true);
    try {
      const promises = Object.entries(attendance).map(([studentId, status]) => {
        return axios.post(`${API}/attendance`, {
          student_id: studentId,
          class_id: selectedClass.id,
          subject_id: selectedSubject.id,
          date: selectedDate,
          status: status
        }, {
          headers: getAuthHeaders()
        });
      });

      await Promise.all(promises);
      toast.success('تم حفظ الحضور بنجاح');
    } catch (error) {
      toast.error('فشل حفظ الحضور');
    } finally {
      setLoading(false);
    }
  };

  return (
    <Layout>
      <div className="space-y-6">
        <div>
          <h1 className="text-3xl font-bold text-slate-900 mb-2">تسجيل الحضور</h1>
          <p className="text-slate-600">سجل حضور الطلاب للحصة</p>
        </div>

        {/* Filters */}
        <Card>
          <CardContent className="p-6">
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              <div>
                <label className="block text-sm font-medium mb-2">الفصل</label>
                <Select value={selectedClass?.id} onValueChange={(value) => {
                  const cls = classes.find(c => c.id === value);
                  setSelectedClass(cls);
                }}>
                  <SelectTrigger data-testid="class-select">
                    <SelectValue placeholder="اختر الفصل" />
                  </SelectTrigger>
                  <SelectContent>
                    {classes.map(cls => (
                      <SelectItem key={cls.id} value={cls.id}>{cls.name}</SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>

              <div>
                <label className="block text-sm font-medium mb-2">المادة</label>
                <Select value={selectedSubject?.id} onValueChange={(value) => {
                  const subject = subjects.find(s => s.id === value);
                  setSelectedSubject(subject);
                }}>
                  <SelectTrigger data-testid="subject-select">
                    <SelectValue placeholder="اختر المادة" />
                  </SelectTrigger>
                  <SelectContent>
                    {subjects.map(subject => (
                      <SelectItem key={subject.id} value={subject.id}>{subject.name}</SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>

              <div>
                <label className="block text-sm font-medium mb-2">التاريخ</label>
                <input
                  type="date"
                  data-testid="date-input"
                  value={selectedDate}
                  onChange={(e) => setSelectedDate(e.target.value)}
                  className="w-full px-3 py-2 border border-slate-300 rounded-md"
                />
              </div>
            </div>
          </CardContent>
        </Card>

        {/* Students List */}
        {students.length > 0 && (
          <Card>
            <CardHeader>
              <CardTitle>قائمة الطلاب ({students.length})</CardTitle>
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
                      <p className="text-sm text-slate-600">المعدل: {student.average_grade}%</p>
                    </div>
                    <div className="flex gap-2">
                      <Button
                        data-testid={`present-${student.full_name}`}
                        onClick={() => handleAttendanceChange(student.id, 'present')}
                        variant={attendance[student.id] === 'present' ? 'default' : 'outline'}
                        className={attendance[student.id] === 'present' ? 'bg-green-600 hover:bg-green-700' : ''}
                      >
                        <CheckCircle size={18} />
                        حاضر
                      </Button>
                      <Button
                        data-testid={`late-${student.full_name}`}
                        onClick={() => handleAttendanceChange(student.id, 'late')}
                        variant={attendance[student.id] === 'late' ? 'default' : 'outline'}
                        className={attendance[student.id] === 'late' ? 'bg-orange-600 hover:bg-orange-700' : ''}
                      >
                        <Clock size={18} />
                        متأخر
                      </Button>
                      <Button
                        data-testid={`absent-${student.full_name}`}
                        onClick={() => handleAttendanceChange(student.id, 'absent')}
                        variant={attendance[student.id] === 'absent' ? 'default' : 'outline'}
                        className={attendance[student.id] === 'absent' ? 'bg-red-600 hover:bg-red-700' : ''}
                      >
                        <XCircle size={18} />
                        غائب
                      </Button>
                    </div>
                  </div>
                ))}
              </div>

              <div className="mt-6 flex justify-end">
                <Button
                  data-testid="save-attendance-button"
                  onClick={saveAttendance}
                  disabled={loading}
                  className="bg-indigo-700 hover:bg-indigo-800 flex items-center gap-2"
                >
                  <Save size={20} />
                  {loading ? 'جاري الحفظ...' : 'حفظ الحضور'}
                </Button>
              </div>
            </CardContent>
          </Card>
        )}
      </div>
    </Layout>
  );
};

export default TeacherAttendance;
