# Speech models

Joey64 downloads one of these the first time a Voice Recognition Unit game is played (Hey You, Pikachu!, Pikachuu Genki de Chuu, Densha de Go! 64), unpacks it on
the device and matches the player's words against the ones the game listens for, offline. The app expects each file's
exact size and MD5 (`voice/SpeechModels.kt`), so a new model here needs an app update too.

| File | Language | Size | MD5 | From |
|---|---|---|---|---|
| `vosk-model-small-en-us-0.15.zip` | English (US and European games) | 41,205,931 | `09ab50ccd62b674cbaa231b825f9c1cb` | alphacephei.com/vosk/models, unchanged |
| `vosk-model-small-ja-0.22.zip` | Japanese (Pikachuu Genki de Chuu, Densha de Go! 64) | 49,704,573 | `0e3163dd62dfb0d823353718ac3cbf79` | alphacephei.com/vosk/models, unchanged |

Vosk models are by Alpha Cephei Inc. under the Apache License 2.0 (`LICENSE-apache-2.0.txt`); the zip is the
original, unchanged.
