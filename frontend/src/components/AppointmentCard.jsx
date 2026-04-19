import { useState } from 'react';
import { appointmentsApi } from '../api/client';
import { Badge } from './ui/Badge';
import { Alert } from './ui/Alert';
import { Spinner } from './ui/Spinner';
import { fmtDate, fmtTime } from '../utils';

export function AppointmentCard({ appt, role, onRefresh }) {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  async function act(action) {
    setLoading(true); setError('');
    try {
      if (action === 'cancel') await appointmentsApi.cancel(appt.id, 'Cancelled by user');
      if (action === 'confirm') await appointmentsApi.confirm(appt.id);
      if (action === 'complete') await appointmentsApi.complete(appt.id);
      onRefresh?.();
    } catch(e) { setError(e.message); }
    finally { setLoading(false); }
  }

  return (
    <div className="card mb-4" style={{ padding:'16px 18px' }}>
      {error && <Alert type="error">{error}</Alert>}
      <div className="flex-between mb-4">
        <div>
          <div style={{ fontWeight:600, fontSize:14 }}>Appt #{appt.id?.slice(0,10)}</div>
          <div className="text-muted">{fmtDate(appt.slot?.slot_date)} — {fmtTime(appt.slot?.start_time)}</div>
        </div>
        <Badge status={appt.status} />
      </div>
      {appt.notes && <div className="text-muted mb-4">📝 {appt.notes}</div>}
      {['booked','confirmed'].includes(appt.status) && (
        <div className="flex-row" style={{ paddingTop:12, borderTop:'1px solid var(--bor)' }}>
          {role === 'patient' && (
            <button className="btn btn-danger btn-sm" disabled={loading} onClick={() => act('cancel')}>
              {loading ? <Spinner /> : 'Cancel'}
            </button>
          )}
          {role === 'doctor' && appt.status === 'booked' && (
            <button className="btn btn-success btn-sm" disabled={loading} onClick={() => act('confirm')}>
              {loading ? <Spinner /> : '✓ Confirm'}
            </button>
          )}
          {role === 'doctor' && appt.status === 'confirmed' && (
            <button className="btn btn-success btn-sm" disabled={loading} onClick={() => act('complete')}>
              {loading ? <Spinner /> : 'Complete'}
            </button>
          )}
          {role === 'doctor' && (
            <button className="btn btn-danger btn-sm" disabled={loading} onClick={() => act('cancel')}>
              {loading ? <Spinner /> : 'Cancel'}
            </button>
          )}
        </div>
      )}
    </div>
  );
}
