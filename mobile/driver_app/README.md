# HalalDelivery Driver App

The existing Flutter driver app provides delivery status updates, live GPS
sharing, and in-app route guidance. Gebeta is the primary directions provider;
the backend normalizes its Valhalla maneuvers and falls back to OSRM route steps
when Gebeta is unavailable. The driver app never contains the Gebeta API key.

## Location sharing

- Going online requires location permission and a fresh GPS fix. GPS fixes are
  streamed and uploaded only while the driver is online.
- The app shows GPS accuracy, the last server-confirmed update, and a stale
  location warning. It does not refresh server timestamps by resending old GPS
  coordinates.
- Android background sharing is optional and requires explicit driver consent,
  Android's “Allow all the time” location permission, and a persistent
  foreground-service notification. Battery restrictions, force-stop, or Android
  terminating the app can interrupt updates; background operation must be
  verified on the target device and is not guaranteed.
- iOS tracking remains foreground-only.

## Navigation

The active delivery screen routes to the restaurant until pickup is confirmed,
then switches to the customer's delivery location and notes. It displays route
distance/ETA, next-step guidance, voice prompts, and recalculates when the
driver leaves the route. If coordinates or turn instructions are unavailable,
the app warns the driver and offers external Maps navigation when an address is
available.

Run the app tests with `flutter test` from this directory. Android build and
background-location behavior require an Android SDK and a real device for
verification.
