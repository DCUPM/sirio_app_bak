import 'package:flutter/foundation.dart';
import 'package:flutter/material.dart';

import 'adapters/user_hive_adapter.dart';
import 'adapters/list_of_strings_hive_adapter.dart';
import 'adapters/uint8list_hive_adapter.dart';
import 'adapters/events_hive_adapter.dart';
import 'adapters/normal_tasks_hive_adapter.dart';
import 'adapters/punctual_tasks_hive_adapter.dart';
import 'adapters/user_task_info_adapter.dart';

import 'xd_login.dart';
import 'xd_inicio.dart';
import 'xd_perfil.dart';
import 'xd_vertareas.dart';

import 'package:hive_flutter/hive_flutter.dart';
import 'package:path_provider/path_provider.dart' as path_provider;


import './api/auth/user_api.dart' as login_api;

Future<void> main() async {
  WidgetsFlutterBinding.ensureInitialized();

  final appDocumentDir = await path_provider.getApplicationDocumentsDirectory();
  ///Hive initialization
  Hive
    ..init(appDocumentDir.path)
    ..registerAdapter(UserHiveAdapter())
    ..registerAdapter(UserProfileHiveAdapter())
    ..registerAdapter(HogarHiveAdapter())
    ..registerAdapter(TipoHiveAdapter())
    ..registerAdapter(ListStringAdapter())
    ..registerAdapter(Uint8ListAdapter())
    ..registerAdapter(UserTaskInfoAdapter())
    ..registerAdapter(NormalTaskHiveAdapter())
    ..registerAdapter(PunctualTaskHiveAdapter())
    ..registerAdapter(EventHiveAdapter())
  ;

  if (kDebugMode) {
    print('Adapter 0: ${Hive.isAdapterRegistered(0)}');
    print('Adapter 1: ${Hive.isAdapterRegistered(1)}');
    print('Adapter 2: ${Hive.isAdapterRegistered(2)}');
    print('Adapter 3: ${Hive.isAdapterRegistered(3)}');
    print('Adapter 4: ${Hive.isAdapterRegistered(4)}');
    print('Adapter 5: ${Hive.isAdapterRegistered(5)}');
    print('Adapter 6: ${Hive.isAdapterRegistered(6)}');
    print('Adapter 7: ${Hive.isAdapterRegistered(7)}');
    print('Adapter 8: ${Hive.isAdapterRegistered(8)}');
    print('Adapter 9: ${Hive.isAdapterRegistered(9)}');
  }

  /// API tests
  // Para probar login: await login_api.userLogin('usuario1@localhost', 'usuario1usuario1');
  await login_api.userLogin('usuario1@localhost', 'usuario1usuario1');


  runApp(const MyApp());
}

class MyApp extends StatelessWidget {
  const MyApp({super.key});
  @override
  Widget build(BuildContext context) {
    return MaterialApp(
        initialRoute: '/login',
        routes: {
          '/login': (context) => LoginScreen(),
          '/inicio': (context) => XDInicio(key: const Key("inicio")),
          '/perfil': (context) => ProfileScreen(),
          '/vertareas': (context) => XdVertareas(),
        }
    );
  }
}
