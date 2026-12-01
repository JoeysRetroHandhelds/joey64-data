# Speech models

Joey64 downloads one of these the first time Hey You, Pikachu! is played (the Voice Recognition Unit), unpacks it on
the device and matches the player's words against the ones the game listens for, offline. The app expects each file's
exact size and MD5 (`voice/SpeechModels.kt`), so a new model here needs an app update too.

| File | Language | Size | MD5 | From |
|---|---|---|---|---|
| `vosk-model-small-en-us-0.15.zip` | English (US and European games) | 41,205,931 | `09ab50ccd62b674cbaa231b825f9c1cb` | alphacephei.com/vosk/models, unchanged |

Vosk models are by Alpha Cephei Inc. under the Apache License 2.0 (`LICENSE-apache-2.0.txt`); the zip is the
original, unchanged.
