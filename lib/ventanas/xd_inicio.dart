import 'package:flutter/material.dart';
import 'package:adobe_xd/page_link.dart';

// Import your actual pages
import 'package:prueba_adobe/ventanas/tareas.dart';
import 'package:prueba_adobe/ventanas/tareas/completartareas.dart';
import 'package:prueba_adobe/ventanas/tareas/objetivos/gestionobjetivos.dart';
import 'package:prueba_adobe/ventanas/usuarios/crearusuario.dart';
import 'package:prueba_adobe/ventanas/tareas/gestiontareas.dart';
import 'package:prueba_adobe/ventanas/eventos.dart';
import 'xd_login.dart';
import 'usuarios/perfil.dart';
import 'tareas/creartipotarea.dart';
import 'package:prueba_adobe/ventanas/tareas/objetivos/crearobjetivos.dart';
import 'usuarios/gestionusuarios.dart';

import 'package:http/http.dart' as http;
import 'package:prueba_adobe/constants/constants.dart' as cst;
import 'package:prueba_adobe/api/hivebox/hive_box_api.dart' as hb;

class XDInicio extends StatefulWidget {
  const XDInicio({super.key});

  @override
  State<XDInicio> createState() => _XDInicioState();
}

class _XDInicioState extends State<XDInicio> {
  // ==============================
  // Layout variables
  // ==============================
  final double buttonHeight = 50.0;
  final double spacing = 12.0;
  final double topMargin = 0.25;

  // ==============================
  // State variables
  // ==============================
  bool? isStaff; // Nullable because it's loaded asynchronously
  bool isLoading = true;

  @override
  void initState() {
    super.initState();
    _loadUserRole();
  }

  // Simulated async fetch for isStaff (replace with your API or local DB call)
  Future<void> _loadUserRole() async {
    await Future.delayed(const Duration(seconds: 1)); // Simulate loading delay

    // Example: Fetch from API or Hive/Isar DB
    bool staffFlag = await fetchIsStaffFromServer();

    setState(() {
      isStaff = staffFlag;
      isLoading = false;
    });
  }

  // Example async method (you will replace this with your actual API call)
  Future<bool> fetchIsStaffFromServer() async {
    bool result = false;

    String token = await hb.getFromBox(
        boxName: cst.tokenBoxName, key: cst.accessKey);
    if (token.isEmpty) {
      throw Exception('Error: Missing access token.');
    }

    final url = Uri.parse(cst.uriUserVerifyStaff);
    final response = await http.get(
      url,
      headers: {
        cst.authHeader: '${cst.authTokenType} $token',
        'Content-Type': 'application/json',
      },
    );

    if (response.statusCode == 200) {
      // final taskData = jsonDecode(response.body);
      // Mostrar el popup de éxito
      result = true;
    }
    else if (response.statusCode == 403) {
      result = false;
    }else {
      throw Exception('Error: Failed to verify user permissions. Status code: '
          '${response.statusCode}');
    }

    return Future.value(result); // Change to false to test layout
  }

  @override
  Widget build(BuildContext context) {
    if (isLoading) {
      return const Scaffold(
        body: Center(child: CircularProgressIndicator()),
      );
    }

    // Filter buttons based on role
    final visibleButtons = _buttonConfigs.where((btn) => btn['isVisible'](isStaff!)).toList();

    // Calculate centered layout dynamically
    final totalHeight = visibleButtons.length * (buttonHeight + spacing) - spacing;
    final screenHeight = MediaQuery.of(context).size.height;
    final startY = (screenHeight - totalHeight) / 2;

    return Scaffold(
      backgroundColor: const Color(0xffffffff),
      body: Stack(
        children: [
          for (int i = 0; i < visibleButtons.length; i++)
            Positioned(
              left: 38,
              right: 38,
              top: startY + i * (buttonHeight + spacing),
              child: _buildButton(
                label: visibleButtons[i]['label'],
                page: visibleButtons[i]['page'],
              ),
            ),
        ],
      ),
    );
  }

  // ==============================
  // Button configuration
  // ==============================
  List<Map<String, dynamic>> get _buttonConfigs => [
    {
      'label': 'Añadir Usuario',
      'page': CrearUsuario(),
      'isVisible': (bool isStaff) => isStaff,
    },
    {
      'label': 'Gestión de Usuarios',
      'page': GestionUsuarios(),
      'isVisible': (bool isStaff) => isStaff,
    },
    {
      'label': 'Ver Perfil',
      'page': ProfileScreen(),
      'isVisible': (bool isStaff) => true,
    },
    {
      'label': 'Tareas',
      'page': TareasScreen(),
      'isVisible': (bool isStaff) => !isStaff,
    },
    {
      'label': 'Eventos',
      'page': EventosScreen(),
      'isVisible': (bool isStaff) => !isStaff,
    },
    {
      'label': 'Crear Tarea',
      'page': CrearTipoTarea(),
      'isVisible': (bool isStaff) => isStaff,
    },
    {
      'label': 'Gestión de Actividades',
      'page': GestionTareas(),
      'isVisible': (bool isStaff) => isStaff,
    },
    {
      'label': 'Crear Objetivo',
      'page': CrearObjetivos(),
      'isVisible': (bool isStaff) => isStaff,
    },
    {
      'label': 'Gestión de Objetivos',
      'page': GestionObjetivos(),
      'isVisible': (bool isStaff) => isStaff,
    },
    {
      'label': 'Completar Tareas',
      'page': CompletarTareasScreen(),
      'isVisible': (bool isStaff) => isStaff,
    },
    {
      'label': 'Cerrar sesión',
      'page': LoginScreen(),
      'isVisible': (bool isStaff) => true,
    },
  ];

  // ==============================
  // Button builder widget
  // ==============================
  Widget _buildButton({
    required String label,
    required Widget page,
  }) {
    return PageLink(
      links: [
        PageLinkInfo(
          transition: LinkTransition.Fade,
          ease: Curves.easeOut,
          duration: 0.3,
          pageBuilder: () => page,
        ),
      ],
      child: Container(
        height: buttonHeight,
        decoration: BoxDecoration(
          color: const Color(0xff2d3f69),
          borderRadius: BorderRadius.circular(17.0),
        ),
        child: Center(
          child: Text(
            label,
            style: const TextStyle(
              fontFamily: 'Poppins',
              fontSize: 15,
              color: Color(0xffededed),
              fontWeight: FontWeight.w300,
            ),
          ),
        ),
      ),
    );
  }
}
