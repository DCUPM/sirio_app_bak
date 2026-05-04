import 'package:flutter/material.dart';
import 'package:adobe_xd/page_link.dart';
import 'package:prueba_adobe/ventanas/tareas.dart';
import 'package:prueba_adobe/ventanas/tareas/completartareas.dart';
import 'package:prueba_adobe/ventanas/tareas/objetivos/gestionobjetivos.dart';
import 'package:prueba_adobe/ventanas/usuarios/crearusuario.dart';
import 'package:prueba_adobe/ventanas/tareas/gestiontareas.dart';
import 'package:prueba_adobe/ventanas/eventos.dart';
import 'login.dart';
import 'usuarios/perfil.dart';
import 'tareas/creartipotarea.dart';
import 'package:prueba_adobe/ventanas/tareas/objetivos/crearobjetivos.dart';
import 'usuarios/gestionusuarios.dart';

import 'package:http/http.dart' as http;
import 'package:prueba_adobe/constants/constants.dart' as cst;
import 'package:prueba_adobe/api/hivebox/hive_box_api.dart' as hb;

class inicio extends StatefulWidget {
  const inicio({super.key});

  @override
  State<inicio> createState() => _inicioState();
}

class _inicioState extends State<inicio> {
  final double buttonHeight = 50.0;
  final double spacing = 12.0;
  final double topMargin = 0.25;
  bool? isStaff;
  bool isLoading = true;

  @override
  void initState() {
    super.initState();
    _loadUserRole();
  }
  Future<void> _loadUserRole() async {
    await Future.delayed(const Duration(seconds: 1));
    bool staffFlag = await fetchIsStaffFromServer();

    setState(() {
      isStaff = staffFlag;
      isLoading = false;
    });
  }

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
      result = true;
    }
    else if (response.statusCode == 403) {
      result = false;
    }else {
      throw Exception('Error: Failed to verify user permissions. Status code: '
          '${response.statusCode}');
    }

    return Future.value(result);
  }

  @override
  Widget build(BuildContext context) {
    if (isLoading) {
      return const Scaffold(
        body: Center(child: CircularProgressIndicator()),
      );
    }

    final visibleButtons = _buttonConfigs.where((btn) => btn['isVisible'](isStaff!)).toList();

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
      'page': Tareas(),
      'isVisible': (bool isStaff) => !isStaff,
    },
    {
      'label': 'Eventos',
      'page': Eventos(),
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
      'page': Login(),
      'isVisible': (bool isStaff) => true,
    },
  ];

  Widget _buildButton({
    required String label,
    required Widget page,
  }) {
    if (label == 'Cerrar sesión') {
      return GestureDetector(
        onTap: () async {
          final confirmed = await showDialog<bool>(
            context: context,
            builder: (ctx) {
              return AlertDialog(
                title: Text(
                  'Cerrar sesión',
                  textAlign: TextAlign.center,
                  style: TextStyle(
                    fontFamily: 'Poppins',
                    fontSize: 20,
                    fontWeight: FontWeight.bold,
                    color: Color(0xff2d3f69),
                  ),
                ),
                content: Text(
                  '¿Está seguro de que desea cerrar sesión?',
                  textAlign: TextAlign.center,
                  style: TextStyle(
                    fontFamily: 'Poppins',
                    fontSize: 16,
                    fontWeight: FontWeight.w300,
                    color: Colors.black,
                  ),
                ),
                actionsPadding: const EdgeInsets.symmetric(horizontal: 12.0, vertical: 8.0),
                actions: [
                  SizedBox(
                    width: double.infinity,
                    child: Row(
                      mainAxisAlignment: MainAxisAlignment.spaceBetween,
                      children: [
                        TextButton(
                          onPressed: () => Navigator.of(ctx).pop(true),
                          style: TextButton.styleFrom(
                            backgroundColor: const Color(0xff2d3f69),
                            foregroundColor: Colors.white,
                          ),
                          child: Text('Aceptar', style: TextStyle(fontFamily: 'Poppins')),
                        ),
                        TextButton(
                          onPressed: () => Navigator.of(ctx).pop(false),
                          child: Text('Cancelar', style: TextStyle(fontFamily: 'Poppins', color: const Color(0xff2d3f69))),
                        ),
                      ],
                    ),
                  ),
                ],
              );
            },
          );

          if (confirmed == true) {
            try {
              // Limpiar tokens
              await hb.putInBox(boxName: cst.tokenBoxName, key: cst.accessKey, value: '');
              await hb.putInBox(boxName: cst.tokenBoxName, key: cst.refreshKey, value: '');
            } catch (e) {
              // Si hay error al limpiar, al menos proceder a la pantalla de login
            }

            Navigator.of(context).pushAndRemoveUntil(
              MaterialPageRoute(builder: (_) => Login()),
              (route) => false,
            );
          }
        },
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
