'use client';

import { useEffect, useState } from 'react';
import { useParams } from 'next/navigation';
import { supabase } from '@/lib/supabase';
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { ScrollArea } from "@/components/ui/scroll-area";
import { User, Bot } from "lucide-react";
import { motion, AnimatePresence } from "framer-motion";

interface Interaction {
  id: number;
  sender_type: string;
  content: string;
  created_at: string;
}

export default function TicketDetail() {
  const { id } = useParams();
  const [interactions, setInteractions] = useState<Interaction[]>([]);

  useEffect(() => {
    async function fetchInteractions() {
      const { data, error } = await supabase
        .from('interactions')
        .select('*')
        .eq('ticket_id', id)
        .order('created_at', { ascending: true });

      if (error) console.error('Error fetching interactions:', error);
      else setInteractions(data || []);
    }

    if (id) fetchInteractions();
  }, [id]);

  return (
    <div className="p-8 max-w-4xl mx-auto">
      <Card className="border-cyan-100">
        <CardHeader className="flex flex-row items-center justify-between border-b border-cyan-50">
          <CardTitle>Ticket #{typeof id === 'string' ? id.slice(0, 8) : ''}</CardTitle>
          <Badge className="bg-cyan-600">Active Conversation</Badge>
        </CardHeader>
        <CardContent className="pt-6">
          <ScrollArea className="h-[500px] w-full pr-4">
            <div className="space-y-6">
              <AnimatePresence>
                {interactions.map((interaction, index) => (
                  <motion.div
                    key={interaction.id}
                    initial={{ opacity: 0, y: 20 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ delay: index * 0.1 }}
                    className={`flex gap-3 ${interaction.sender_type === 'agent' ? 'justify-end' : 'justify-start'}`}
                  >
                    {interaction.sender_type !== 'agent' && (
                      <div className="w-8 h-8 rounded-full bg-secondary flex items-center justify-center shrink-0">
                        <User className="w-5 h-5" />
                      </div>
                    )}

                    <div className={`p-4 rounded-2xl max-w-[80%] ${interaction.sender_type === 'agent' ? 'bg-cyan-600 text-white' : 'bg-zinc-100 text-zinc-900'}`}>
                      <p className="text-xs font-bold mb-1 opacity-70 uppercase">{interaction.sender_type}</p>
                      <p className="text-sm leading-relaxed">{interaction.content}</p>
                    </div>

                    {interaction.sender_type === 'agent' && (
                      <div className="w-8 h-8 rounded-full bg-cyan-100 flex items-center justify-center shrink-0">
                        <Bot className="w-5 h-5 text-cyan-700" />
                      </div>
                    )}
                  </motion.div>
                ))}
              </AnimatePresence>
            </div>
          </ScrollArea>
        </CardContent>
      </Card>
    </div>
  );
}
