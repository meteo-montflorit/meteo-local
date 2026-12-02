/*
 * Copyright 2020 Google Inc.
 *
 * Licensed under the Apache License, Version 2.0 (the "License");
 * you may not use this file except in compliance with the License.
 * You may obtain a copy of the License at
 *
 *      http://www.apache.org/licenses/LICENSE-2.0
 *
 * Unless required by applicable law or agreed to in writing, software
 * distributed under the License is distributed on an "AS IS" BASIS,
 * WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
 * See the License for the specific language governing permissions and
 * limitations under the License.
 */
package io.github.meteo_montflorit;

// La de Bubblewrap, amb un canvi (ADR 0131, 28-11-2026): si el mòbil deixa
// posar ginys des de l'app, la web s'obre amb «?giny=1» i ofereix el botó
// que el posa d'un toc (PosaGiny). «bubblewrap update» la torna a escriure a
// app/src; construeix.sh hi copia aquesta. I un altre (02-12-2026): en obrir
// l'app, el giny es posa al dia, per si el mòbil n'ha retallat les
// actualitzacions.

import android.appwidget.AppWidgetManager;
import android.content.ComponentName;
import android.content.Context;
import android.content.pm.ActivityInfo;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;



public class LauncherActivity
        extends com.google.androidbrowserhelper.trusted.LauncherActivity {
    

    

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        // Setting an orientation crashes the app due to the transparent background on Android 8.0
        // Oreo and below. We only set the orientation on Oreo and above. This only affects the
        // splash screen and Chrome will still respect the orientation.
        // See https://github.com/GoogleChromeLabs/bubblewrap/issues/496 for details.
        if (Build.VERSION.SDK_INT > Build.VERSION_CODES.O) {
            setRequestedOrientation(ActivityInfo.SCREEN_ORIENTATION_UNSPECIFIED);
        } else {
            setRequestedOrientation(ActivityInfo.SCREEN_ORIENTATION_UNSPECIFIED);
        }
        posaAlDiaGiny();
    }

    // Si hi ha algun giny a la pantalla d'inici, el posa al dia i s'assegura que la feina que
    // l'actualitza cada mitja hora està programada (ADR 0131).
    private void posaAlDiaGiny() {
        try {
            Context app = getApplicationContext();
            int[] ginys = AppWidgetManager.getInstance(app)
                .getAppWidgetIds(new ComponentName(app, GinyProvider.class));
            if (ginys == null || ginys.length == 0) return;
            GinyFeina.programa(app);
            GinyProvider.descarrega(app, null);
        } catch (RuntimeException e) {
            // El giny no ha d'impedir mai que s'obri l'app.
        }
    }

    @Override
    protected Uri getLaunchingUrl() {
        // Get the original launch Url.
        Uri uri = super.getLaunchingUrl();
        if (uri == null || uri.getQueryParameter("giny") != null || !potPosarGiny()) return uri;
        return uri.buildUpon().appendQueryParameter("giny", "1").build();
    }

    // Android 8 o més i un llançador que ho admeti (no tots ho fan).
    private boolean potPosarGiny() {
        if (Build.VERSION.SDK_INT < Build.VERSION_CODES.O) return false;
        try {
            return AppWidgetManager.getInstance(this).isRequestPinAppWidgetSupported();
        } catch (RuntimeException e) {
            return false;
        }
    }
}
