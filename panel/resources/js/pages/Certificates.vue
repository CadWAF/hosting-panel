<script setup lang="ts">
import { Head, router } from '@inertiajs/vue3';
import { LockKeyholeIcon } from '@lucide/vue';
import PageHeader from '@/components/app/PageHeader.vue';
import ServiceDown from '@/components/app/ServiceDown.vue';
import TaskPanel from '@/components/app/TaskPanel.vue';
import { Alert, AlertDescription, AlertTitle } from '@/components/ui/alert';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import { Card } from '@/components/ui/card';
import { act } from '@/composables/useActions';
import { rpc } from '@/composables/useRpc';
import { useInterval, useTask } from '@/composables/useTask';
import { useI18n } from '@/composables/useI18n';

const { t } = useI18n();

interface Cert { role: 'mail' | 'webmail' | 'panel'; host: string; present: boolean; not_after?: string; days_left: number }
const props = defineProps<{ certs: Cert[]; settings: { installed?: boolean }; available: boolean }>();

const reload = () => router.reload({ only: ['certs', 'settings'] });
useInterval(reload, 15000);
const { task, follow, dismiss } = useTask('mail', () => reload());

const label: Record<string, string> = { mail: 'Mail server', webmail: 'Webmail', panel: 'Panel' };
const date = (s?: string) => (s ? new Date(s).toLocaleDateString() : '');

async function issue(c: Cert) {
    const r = await act(rpc('mail', 'issueCertificate', c.role));
    if (r.ok) follow(r.data?.id);
}
</script>

<template>
    <Head :title="t('Certificates')" />
    <PageHeader :title="t('Certificates')" :description="t('HTTPS certificates for the server\'s own hosts: mail, webmail and this Panel. Certificates for Sites are managed on each Site.')" />

    <ServiceDown v-if="!available" name="Mail" />

    <Alert v-if="available && !certs.length">
        <AlertTitle>{{ t('No hosts to secure yet') }}</AlertTitle>
        <AlertDescription>{{ t('Set the mail hostname and webmail address on the Mail page first.') }}</AlertDescription>
    </Alert>
    <TaskPanel :task="task" @dismiss="dismiss" />

    <Card v-for="c in certs" :key="c.role" class="gap-2 p-4">
        <div class="flex flex-wrap items-center justify-between gap-3">
            <div class="flex items-center gap-3">
                <LockKeyholeIcon class="text-muted-foreground size-5" />
                <div>
                    <p class="font-medium">{{ c.host }}</p>
                    <p class="text-muted-foreground text-sm">{{ t(label[c.role]) }}</p>
                </div>
            </div>
            <div class="flex items-center gap-2">
                <Badge v-if="!c.present" variant="outline" class="border-destructive/30 text-destructive">{{ t('No certificate') }}</Badge>
                <Badge v-else-if="c.days_left < 14" variant="outline" class="border-warning/30 text-warning">{{ t('Expires in {n} days', { n: c.days_left }) }}</Badge>
                <Badge v-else variant="outline" class="border-success/30 text-success">{{ t('Valid until {date}', { date: date(c.not_after) }) }}</Badge>
                <Button v-if="c.role !== 'panel'" size="sm" :variant="c.present ? 'outline' : 'default'" :disabled="task?.status === 'running'" @click="issue(c)">
                    {{ c.present ? t('Renew') : t('Issue certificate') }}
                </Button>
            </div>
        </div>
        <p v-if="!c.present && c.role !== 'panel'" class="text-muted-foreground text-sm">{{ t('The name must point to this server (a Cloudflare proxy is fine) and port 80 must be reachable.') }}</p>
        <p v-if="c.role === 'panel'" class="text-muted-foreground text-sm">{{ t('Renewed automatically by certbot; shown here for control.') }}</p>
    </Card>
</template>
