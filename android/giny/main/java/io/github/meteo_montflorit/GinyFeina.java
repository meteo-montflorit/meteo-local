// SPDX-License-Identifier: AGPL-3.0-or-later
// La feina programada que posa al dia el giny (ADR 0131, canvi del 02-12-2026).
// L'actualització de mitja hora d'Android (updatePeriodMillis) no n'hi ha prou:
// alguns mòbils la retallen (un Honor la va passar a una al dia), i quan el
// sistema congela l'app la descàrrega es queda sense xarxa. Una feina del
// JobScheduler, que el sistema només engega quan hi ha xarxa, sí que es
// compleix en aquests mòbils. L'actualització d'Android es queda com a segona via.
package io.github.meteo_montflorit;

import android.app.job.JobInfo;
import android.app.job.JobParameters;
import android.app.job.JobScheduler;
import android.app.job.JobService;
import android.content.ComponentName;
import android.content.Context;

public class GinyFeina extends JobService {
    static final int ID = 131;
    static final long CADA_MS = 30 * 60_000L;
    // Marge que té el sistema per agrupar-la amb altres feines (de 20 a 30 minuts).
    static final long MARGE_MS = 10 * 60_000L;

    /** La programa si no ho està ja (si es tornés a programar, el compte de la mitja hora tornaria a començar). */
    static void programa(Context context) {
        try {
            JobScheduler feines = context.getSystemService(JobScheduler.class);
            if (feines == null || feines.getPendingJob(ID) != null) return;
            feines.schedule(new JobInfo.Builder(ID, new ComponentName(context, GinyFeina.class))
                .setRequiredNetworkType(JobInfo.NETWORK_TYPE_ANY)
                .setPeriodic(CADA_MS, MARGE_MS)
                .build());
        } catch (RuntimeException e) {
            // Si el sistema no la vol, el giny segueix amb l'actualització d'Android.
        }
    }

    /** Sense cap giny a la pantalla, res a posar al dia. */
    static void atura(Context context) {
        JobScheduler feines = context.getSystemService(JobScheduler.class);
        if (feines != null) feines.cancel(ID);
    }

    @Override
    public boolean onStartJob(JobParameters parametres) {
        GinyProvider.descarrega(getApplicationContext(), () -> jobFinished(parametres, false));
        return true;
    }

    @Override
    public boolean onStopJob(JobParameters parametres) {
        // Si el sistema l'atura a mitges, la següent ja vindrà amb la mitja hora.
        return false;
    }
}
