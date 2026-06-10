'use client';

import { useEffect, useState } from 'react';
import { supabase } from '@/lib/supabase';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import SupportForm from '@/components/SupportForm';
import { motion, AnimatePresence } from "framer-motion";

interface Ticket {
  id: string;
  customer_phone: string;
  subject: string;
  status: string;
  created_at: string;
}

export default function Dashboard() {
  const [tickets, setTickets] = useState<Ticket[]>([]);

  useEffect(() => {
    async function fetchTickets() {
      const { data, error } = await supabase
        .from('tickets')
        .select('*')
        .order('created_at', { ascending: false });

      if (error) console.error('Error fetching tickets:', error);
      else setTickets(data || []);
    }

    fetchTickets();
    const channel = supabase
      .channel('tickets_channel')
      .on('postgres_changes', { event: '*', schema: 'public', table: 'tickets' }, fetchTickets)
      .subscribe();

    return () => { supabase.removeChannel(channel); };
  }, []);

  const stats = [
    { title: "Total Tickets", value: tickets.length },
    { title: "Open Issues", value: tickets.filter(t => t.status === 'open').length },
    { title: "Resolution Rate", value: "85%" }
  ];

  return (
    <div className="min-h-screen bg-zinc-950 p-8 relative overflow-hidden text-zinc-50">
      {/* Ambient Background Glow */}
      <div className="absolute top-0 left-0 w-96 h-96 bg-cyan-500/20 rounded-full blur-[128px] -z-10" />
      <div className="absolute bottom-0 right-0 w-96 h-96 bg-indigo-500/20 rounded-full blur-[128px] -z-10" />

      <motion.h1
        initial={{ opacity: 0, y: -20 }}
        animate={{ opacity: 1, y: 0 }}
        className="text-5xl font-extrabold tracking-tight mb-12 text-center"
      >
        Digital FTE <span className="text-cyan-400">Command Center</span>
      </motion.h1>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-12">
        {stats.map((s, i) => (
          <motion.div
            key={s.title}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: i * 0.1 }}
          >
            <Card className="glass border-cyan-500/20 text-white">
              <CardHeader className="pb-2"><CardTitle className="text-sm font-medium text-zinc-400">{s.title}</CardTitle></CardHeader>
              <CardContent><div className="text-4xl font-bold text-cyan-300">{s.value}</div></CardContent>
            </Card>
          </motion.div>
        ))}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        <div className="lg:col-span-1">
          <SupportForm />
        </div>
        <div className="lg:col-span-2">
          <Card className="glass border-cyan-500/20 text-white">
            <CardHeader><CardTitle className="text-white">Ticket Registry</CardTitle></CardHeader>
            <CardContent>
              <Table>
                <TableHeader>
                  <TableRow className="border-zinc-700 hover:bg-transparent">
                    <TableHead className="text-cyan-300">ID</TableHead>
                    <TableHead className="text-cyan-300">Subject</TableHead>
                    <TableHead className="text-cyan-300">Status</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  <AnimatePresence>
                    {tickets.map((ticket) => (
                      <motion.tr
                        key={ticket.id}
                        initial={{ opacity: 0, x: -20 }}
                        animate={{ opacity: 1, x: 0 }}
                        exit={{ opacity: 0, x: 20 }}
                        className="cursor-pointer hover:bg-cyan-950/30 border-zinc-700"
                        onClick={() => window.location.href = `/tickets/${ticket.id}`}
                      >
                        <TableCell className="font-mono text-xs text-cyan-200">#{ticket.id.slice(0, 8)}</TableCell>
                        <TableCell className="font-medium">{ticket.subject}</TableCell>
                        <TableCell>
                          <Badge className="bg-cyan-600 hover:bg-cyan-700">{ticket.status}</Badge>
                        </TableCell>
                      </motion.tr>
                    ))}
                  </AnimatePresence>
                </TableBody>
              </Table>
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  );
}
