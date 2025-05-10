// lib/xd_inicio.dart
import 'package:flutter/material.dart';
import 'package:adobe_xd/pinned.dart';
import 'package:prueba_adobe/tareas.dart';
import 'package:prueba_adobe/crearusuario.dart';
import './xd_login.dart';
import 'package:adobe_xd/page_link.dart';
import './xd_perfil.dart';
import 'xd_vertareas.dart';
import 'creartipotarea.dart'; // Importa la nueva ventana CrearTipoTarea
import 'gestiontareas.dart'; // Importa la ventana GestionTareas
import 'gestionusuarios.dart';

class XDInicio extends StatelessWidget {
  XDInicio({
    required Key key,
  }) : super(key: key);
  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: const Color(0xffffffff),
      body: Stack(
        children: <Widget>[
          Pinned.fromPins(
            Pin(start: 38.0, end: 38.0),
            Pin(size: 50.0, middle: 0.8348),
            child: Stack(
              children: <Widget>[
                PageLink(
                  links: [
                    PageLinkInfo(
                      transition: LinkTransition.Fade,
                      ease: Curves.easeOut,
                      duration: 0.3,
                      pageBuilder: () => LoginScreen(),
                    ),
                  ],
                  child: Container(
                    decoration: BoxDecoration(
                      color: const Color(0xff2d3f69),
                      borderRadius: BorderRadius.circular(17.0),
                    ),
                  ),
                ),
                Align(
                  alignment: Alignment(0.0, 0.034),
                  child: SizedBox(
                    width: 46.0,
                    height: 21.0,
                    child: Text(
                      'Volver',
                      style: TextStyle(
                        fontFamily: 'Poppins',
                        fontSize: 15,
                        color: const Color(0xffededed),
                        fontWeight: FontWeight.w300,
                      ),
                      softWrap: false,
                    ),
                  ),
                ),
              ],
            ),
          ),
          Pinned.fromPins(
            Pin(start: 38.0, end: 38.0),
            Pin(size: 50.0, middle: 0.3855), // Ajusta la posición hacia arriba
            child: Stack(
              children: <Widget>[
                PageLink(
                  links: [
                    PageLinkInfo(
                      transition: LinkTransition.Fade,
                      ease: Curves.easeOut,
                      duration: 0.3,
                      pageBuilder: () => CrearUsuario(),
                    )],
                  child: Container(
                    decoration: BoxDecoration(
                      color: const Color(0xff2d3f69),
                      borderRadius: BorderRadius.circular(17.0),
                    ),
                  ),
                ),
                Align(
                  alignment: Alignment(0.0, 0.034),
                  child: SizedBox(
                    width: 108.0,
                    height: 21.0,
                    child: Text(
                      'Añadir usuario',
                      style: TextStyle(
                        fontFamily: 'Poppins',
                        fontSize: 15,
                        color: const Color(0xffededed),
                        fontWeight: FontWeight.w300,
                      ),
                      softWrap: false,
                    ),
                  ),
                ),
              ],
            ),
          ),
          Pinned.fromPins(
            Pin(start: 38.0, end: 38.0),
            Pin(size: 50.0, middle: 0.456), // Ajusta la posición debajo de "Añadir usuario"
            child: Stack(
              children: <Widget>[
                PageLink(
                  links: [
                    PageLinkInfo(
                      transition: LinkTransition.Fade,
                      ease: Curves.easeOut,
                      duration: 0.3,
                      pageBuilder: () => GestionUsuarios(), // Navega a gestionusuarios.dart
                    ),
                  ],
                  child: Container(
                    decoration: BoxDecoration(
                      color: const Color(0xff2d3f69),
                      borderRadius: BorderRadius.circular(17.0),
                    ),
                  ),
                ),
                Align(
                  alignment: Alignment(0.0, 0.034),
                  child: SizedBox(
                    width: 150.0,
                    height: 21.0,
                    child: Text(
                      'Gestión de Usuarios',
                      style: TextStyle(
                        fontFamily: 'Poppins',
                        fontSize: 15,
                        color: const Color(0xffededed),
                        fontWeight: FontWeight.w300,
                      ),
                      softWrap: false,
                    ),
                  ),
                ),
              ],
            ),
          ),
          Pinned.fromPins(
            Pin(start: 38.0, end: 38.0),
            Pin(size: 50.0, middle: 0.301), // Ajusta la posición hacia arriba
            child: Stack(
              children: <Widget>[
                PageLink(
                  links: [
                    PageLinkInfo(
                      transition: LinkTransition.Fade,
                      ease: Curves.easeOut,
                      duration: 0.3,
                      pageBuilder: () => ProfileScreen(),
                    ),
                  ],
                  child: Container(
                    decoration: BoxDecoration(
                      color: const Color(0xff2d3f69),
                      borderRadius: BorderRadius.circular(17.0),
                    ),
                  ),
                ),
                Align(
                  alignment: Alignment(0.004, 0.034),
                  child: SizedBox(
                    width: 65.0,
                    height: 21.0,
                    child: Text(
                      'Ver perfil',
                      style: TextStyle(
                        fontFamily: 'Poppins',
                        fontSize: 15,
                        color: const Color(0xffededed),
                        fontWeight: FontWeight.w300,
                      ),
                      softWrap: false,
                    ),
                  ),
                ),
              ],
            ),
          ),
          Pinned.fromPins(
            Pin(start: 38.0, end: 38.0),
            Pin(size: 50.0, middle: 0.528), // Ajusta la posición hacia arriba
            child: Stack(
              children: <Widget>[
                PageLink(
                  links: [
                    PageLinkInfo(
                      transition: LinkTransition.Fade,
                      ease: Curves.easeOut,
                      duration: 0.3,
                      pageBuilder: () => TareasScreen(),
                    ),
                  ],
                  child: Container(
                    decoration: BoxDecoration(
                      color: const Color(0xff2d3f69),
                      borderRadius: BorderRadius.circular(17.0),
                    ),
                  ),
                ),
                Align(
                  alignment: Alignment(0.0, 0.034),
                  child: SizedBox(
                    width: 65.0,
                    height: 21.0,
                    child: Text(
                      'Tareas',
                      style: TextStyle(
                        fontFamily: 'Poppins',
                        fontSize: 15,
                        color: const Color(0xffededed),
                        fontWeight: FontWeight.w300,
                      ),
                      softWrap: false,
                    ),
                  ),
                ),
              ],
            ),
          ),
          Pinned.fromPins(
            Pin(start: 38.0, end: 38.0),
            Pin(size: 50.0, middle: 0.601), // Ajusta la posición hacia arriba
            child: Stack(
              children: <Widget>[
                PageLink(
                  links: [
                    PageLinkInfo(
                      transition: LinkTransition.Fade,
                      ease: Curves.easeOut,
                      duration: 0.3,
                      pageBuilder: () => CrearTipoTarea(), // Navega a CrearTareas
                    ),
                  ],
                  child: Container(
                    decoration: BoxDecoration(
                      color: const Color(0xff2d3f69),
                      borderRadius: BorderRadius.circular(17.0),
                    ),
                  ),
                ),
                Align(
                  alignment: Alignment(0.0, 0.034),
                  child: SizedBox(
                    width: 100.0,
                    height: 21.0,
                    child: Text(
                      'Crear Tarea',
                      style: TextStyle(
                        fontFamily: 'Poppins',
                        fontSize: 15,
                        color: const Color(0xffededed),
                        fontWeight: FontWeight.w300,
                      ),
                      softWrap: false,
                    ),
                  ),
                ),
              ],
            ),
          ),
          Pinned.fromPins(
            Pin(start: 38.0, end: 38.0),
            Pin(size: 50.0, middle: 0.701), // Ajusta la posición hacia arriba
            child: Stack(
              children: <Widget>[
                PageLink(
                  links: [
                    PageLinkInfo(
                      transition: LinkTransition.Fade,
                      ease: Curves.easeOut,
                      duration: 0.3,
                      pageBuilder: () => GestionTareas(), // Navega a GestionTareas
                    ),
                  ],
                  child: Container(
                    decoration: BoxDecoration(
                      color: const Color(0xff2d3f69),
                      borderRadius: BorderRadius.circular(17.0),
                    ),
                  ),
                ),
                Align(
                  alignment: Alignment(0.0, 0.034),
                  child: SizedBox(
                    width: 150.0,
                    height: 21.0,
                    child: Text(
                      'Gestión de Tareas',
                      style: TextStyle(
                        fontFamily: 'Poppins',
                        fontSize: 15,
                        color: const Color(0xffededed),
                        fontWeight: FontWeight.w300,
                      ),
                      softWrap: false,
                    ),
                  ),
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }
}