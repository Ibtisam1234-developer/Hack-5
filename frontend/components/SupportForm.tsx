'use client';

import React, { useState } from 'react';
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";
import { Label } from "@/components/ui/label";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Loader2, CheckCircle2 } from "lucide-react";

const CATEGORIES = [
  { value: 'general', label: 'General Question' },
  { value: 'technical', label: 'Technical Support' },
  { value: 'billing', label: 'Billing Inquiry' },
  { value: 'bug_report', label: 'Bug Report' },
  { value: 'feedback', label: 'Feedback' }
];

export default function SupportForm({ apiEndpoint = 'http://localhost:8000/support/submit' }) {
  const [formData, setFormData] = useState({
    name: '',
    email: '',
    phone: '',
    subject: '',
    category: 'general',
    message: ''
  });

  const [status, setStatus] = useState('idle'); // 'idle', 'submitting', 'success', 'error'
  const [ticketId, setTicketId] = useState(null);
  const [error, setError] = useState(null);
  const [logs, setLogs] = useState<string[]>(['Dashboard initialized.']);

  const addLog = (msg: string) => {
    setLogs(prev => [`[${new Date().toLocaleTimeString()}] ${msg}`, ...prev]);
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setStatus('submitting');
    addLog('Submitting ticket...');

    try {
      const response = await fetch(apiEndpoint, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(formData)
      });

      if (!response.ok) {
        const errorData = await response.json();
        addLog(`Error: ${errorData.detail || 'Submission failed'}`);
        throw new Error(errorData.detail || 'Submission failed');
      }

      const data = await response.json();
      addLog(`Success! Ticket created: ${data.ticket_id}`);
      setTicketId(data.ticket_id);
      setStatus('success');
    } catch (err: any) {
      setError(err.message);
      setStatus('error');
    }
  };

  if (status === 'success') {
    return (
      <Card className="max-w-2xl mx-auto glass border-cyan-500/20 text-white">
        <CardContent className="pt-6 text-center">
          <CheckCircle2 className="w-16 h-16 text-green-500 mx-auto mb-4" />
          <h2 className="text-2xl font-bold mb-2">Thank You!</h2>
          <p className="text-zinc-400 mb-4">Your support request has been submitted.</p>
          <div className="bg-zinc-800 rounded-lg p-4 font-mono font-bold text-lg text-white mb-6">{ticketId}</div>
          <Button
            onClick={() => {
              setStatus('idle');
              setFormData({ name: '', email: '', phone: '', subject: '', category: 'general', message: '' });
            }}
            className="w-full bg-cyan-600 hover:bg-cyan-700"
          >
            Submit Another Request
          </Button>
        </CardContent>
      </Card>
    );
  }

  return (
    <Card className="max-w-2xl mx-auto glass border-cyan-500/20 text-white">
      <CardHeader>
        <CardTitle className="text-cyan-400">Contact Support</CardTitle>
        <CardDescription className="text-zinc-400">Fill out the form and our AI assistant will respond shortly.</CardDescription>
      </CardHeader>
      <CardContent>
        <form onSubmit={handleSubmit} className="space-y-4">
          <div className="grid grid-cols-2 gap-4">
            <div className="space-y-2">
              <Label htmlFor="name">Name</Label>
              <Input id="name" className="bg-zinc-800 border-zinc-700 text-white" required value={formData.name} onChange={e => setFormData({...formData, name: e.target.value})} placeholder="John Doe" />
            </div>
            <div className="space-y-2">
              <Label htmlFor="email">Email</Label>
              <Input id="email" type="email" className="bg-zinc-800 border-zinc-700 text-white" required value={formData.email} onChange={e => setFormData({...formData, email: e.target.value})} placeholder="john@example.com" />
            </div>
          </div>
          <div className="space-y-2">
            <Label htmlFor="phone">Phone Number (Optional - for WhatsApp)</Label>
            <Input id="phone" className="bg-zinc-800 border-zinc-700 text-white" value={formData.phone} onChange={e => setFormData({...formData, phone: e.target.value})} placeholder="923332191214" />
          </div>
          <div className="space-y-2">
            <Label htmlFor="subject">Subject</Label>
            <Input id="subject" className="bg-zinc-800 border-zinc-700 text-white" required value={formData.subject} onChange={e => setFormData({...formData, subject: e.target.value})} placeholder="Brief description of your issue" />
          </div>
          <div className="space-y-2">
            <Label htmlFor="category">Category</Label>
            <Select onValueChange={(value: string | null) => value && setFormData(prev => ({...prev, category: value}))} defaultValue="general">
              <SelectTrigger className="bg-zinc-800 border-zinc-700 text-white">
                <SelectValue placeholder="Select a category" />
              </SelectTrigger>
              <SelectContent className="bg-zinc-800 border-zinc-700 text-white">
                {CATEGORIES.map(cat => <SelectItem key={cat.value} value={cat.value}>{cat.label}</SelectItem>)}
              </SelectContent>
            </Select>
          </div>
          <div className="space-y-2">
            <Label htmlFor="message">How can we help?</Label>
            <Textarea id="message" className="bg-zinc-800 border-zinc-700 text-white" required rows={5} value={formData.message} onChange={e => setFormData({...formData, message: e.target.value})} placeholder="Please describe your issue in detail..." />
          </div>
          <Button type="submit" className="w-full bg-cyan-600 hover:bg-cyan-700" disabled={status === 'submitting'}>
            {status === 'submitting' ? <><Loader2 className="mr-2 h-4 w-4 animate-spin"/> Submitting...</> : 'Submit Request'}
          </Button>
          <div className="mt-6 border-t pt-4 border-zinc-700">
            <Label className="text-zinc-400 text-xs uppercase">Activity Log</Label>
            <div className="mt-2 h-24 overflow-y-auto bg-black text-green-400 p-2 rounded text-xs font-mono">
              {logs.map((log, i) => <div key={i}>{log}</div>)}
            </div>
          </div>
        </form>
      </CardContent>
    </Card>
  );
}
