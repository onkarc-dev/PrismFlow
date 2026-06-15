'use client';
import { useState } from 'react';
import { useSearchParams } from 'next/navigation';
import { api, formatApiError, saveAuth } from '../../lib/api';

export default function LoginForm() {
  const searchParams = useSearchParams();
  const expired = searchParams.get('expired') === '1';

  const [email, setEmail] = useState('demo@prismflow.com');
  const [password, setPassword] = useState('demo123');
  const [name, setName] = useState('Onkar');
  const [msg, setMsg] = useState(
    expired
      ? 'Your session expired. Please log in again.'
      : 'Use demo@prismflow.com / demo123 or register a new user.'
  );
  const [busy, setBusy] = useState(false);

  async function login() {
    if (!email.trim() || !password) {
      setMsg('Email and password are required.');
      return;
    }
    setBusy(true);
    setMsg('Logging in…');
    try {
      const data = await api('/auth/login', {
        method: 'POST',
        body: JSON.stringify({ email: email.trim(), password }),
      });
      saveAuth(data);
      setMsg('Login successful. Redirecting…');
      window.location.href = '/dashboard';
    } catch (e) {
      setMsg('Login failed: ' + formatApiError(e));
      setBusy(false);
    }
  }

  async function register() {
    if (!email.trim() || !password) {
      setMsg('Email and password are required.');
      return;
    }
    if (password.length < 6) {
      setMsg('Password must be at least 6 characters.');
      return;
    }
    setBusy(true);
    setMsg('Creating account…');
    try {
      const data = await api('/auth/register', {
        method: 'POST',
        body: JSON.stringify({ email: email.trim(), password, name: name.trim() }),
      });
      saveAuth(data);
      setMsg('Registered. Redirecting…');
      window.location.href = '/dashboard';
    } catch (e) {
      setMsg('Register failed: ' + formatApiError(e));
      setBusy(false);
    }
  }

  return (
    <>
      <div className="hero">
        <h1>Login / Register</h1>
        <p className="muted">Real local auth backed by FastAPI + SQLite. This is demo-safe, not production security.</p>
      </div>
      <div className="card" style={{ maxWidth: 560 }}>
        <label>Name<input value={name} onChange={e => setName(e.target.value)} disabled={busy} /></label><br /><br />
        <label>Email<input value={email} onChange={e => setEmail(e.target.value)} disabled={busy} /></label><br /><br />
        <label>Password<input type="password" value={password} onChange={e => setPassword(e.target.value)} disabled={busy} /></label><br /><br />
        <button onClick={login} disabled={busy}>Login</button>{' '}
        <button className="secondary" onClick={register} disabled={busy}>Register</button>
        <p className="muted">{msg}</p>
      </div>
    </>
  );
}
