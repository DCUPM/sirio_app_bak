import 'package:flutter/foundation.dart';
import 'package:flutter/material.dart';

/*import 'adapters/user_hive_adapter.dart';
import 'adapters/list_of_strings_hive_adapter.dart';
import 'adapters/uint8list_hive_adapter.dart';
import 'adapters/events_hive_adapter.dart';
import 'adapters/normal_tasks_hive_adapter.dart';
import 'adapters/punctual_tasks_hive_adapter.dart';
import 'adapters/user_task_info_adapter.dart';

import 'api/hivebox/hive_box_api.dart';*/
import 'xd_login.dart';
import 'xd_inicio.dart';
import 'usuarios/perfil.dart';
//import 'xd_vertareas.dart';
import 'tareas.dart';

import 'package:hive_flutter/hive_flutter.dart';
import 'package:path_provider/path_provider.dart' as path_provider;


//import './api/auth/user_api.dart' as login_api;

Future<void> main() async {
  WidgetsFlutterBinding.ensureInitialized();
  final appDocumentDir = await path_provider.getApplicationDocumentsDirectory();
  Hive.init(appDocumentDir.path);
  /*///Hive initialization
  Hive
    ..init(appDocumentDir.path)
    ..registerAdapter(ListStringAdapter())
    ..registerAdapter(Uint8ListAdapter())
    ..registerAdapter(HogarHiveAdapter())
    ..registerAdapter(TipoHiveAdapter())
    ..registerAdapter(UserTaskInfoAdapter())
    ..registerAdapter(UserProfileHiveAdapter())
    ..registerAdapter(UserHiveAdapter())
    ..registerAdapter(NormalTaskHiveAdapter())
    ..registerAdapter(PunctualTaskHiveAdapter())
    ..registerAdapter(EventHiveAdapter())
  ;

  for (int i = 0; i <= 9; i++) {
    debugPrint('Adapter $i registered: ${Hive.isAdapterRegistered(i)}');
  }
  //await clearHiveBoxes();

  /// API tests
  // Para probar login: await login_api.userLogin('usuario1@localhost', 'usuario1usuario1');
  await login_api.userLogin('admin1@localhost', 'admin1');

*/
  runApp(const MyApp());
}

class MyApp extends StatelessWidget {
  const MyApp({super.key});
  @override
  Widget build(BuildContext context) {
    return MaterialApp(
        debugShowCheckedModeBanner: false,
        initialRoute: '/login',
        routes: {
          '/login': (context) => LoginScreen(),
          '/inicio': (context) => XDInicio(key: const Key("inicio")),
          '/perfil': (context) => ProfileScreen(),
          '/vertareas': (context) => TareasScreen(),
        }
    );
  }
}
