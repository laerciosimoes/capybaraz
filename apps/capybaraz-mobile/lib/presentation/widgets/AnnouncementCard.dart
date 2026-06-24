import 'package:flutter/material.dart';
import 'package:url_launcher/url_launcher.dart';
import '../../domain/entities/Announcement.dart';
import '../../infrastructure/repositories/AnnouncementRepository.dart';

class AnnouncementCard extends StatefulWidget {
  final Announcement announcement;
  final AnnouncementRepository repo;

  const AnnouncementCard({
    super.key,
    required this.announcement,
    required this.repo,
  });

  @override
  State<AnnouncementCard> createState() => _AnnouncementCardState();
}

class _AnnouncementCardState extends State<AnnouncementCard> {
  bool _clicking = false;

  final _typeLabels = const {
    'SERVICE': 'Serviço',
    'PRODUCT': 'Produto',
    'TELEMEDICINE': 'Teleconsulta',
  };

  Future<void> _handleClick() async {
    if (_clicking) return;
    setState(() => _clicking = true);
    try {
      final url = await widget.repo.registerClick(widget.announcement.id);
      if (url != null && mounted) {
        await launchUrl(Uri.parse(url), mode: LaunchMode.externalApplication);
      }
    } catch (_) {
      if (widget.announcement.externalUrl != null && mounted) {
        await launchUrl(
          Uri.parse(widget.announcement.externalUrl!),
          mode: LaunchMode.externalApplication,
        );
      }
    } finally {
      if (mounted) setState(() => _clicking = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final a = widget.announcement;
    final typeLabel = _typeLabels[a.type] ?? a.type;

    return Container(
      margin: const EdgeInsets.symmetric(vertical: 4),
      padding: const EdgeInsets.all(14),
      decoration: BoxDecoration(
        color: const Color(0xFFF0F7FF),
        borderRadius: BorderRadius.circular(16),
        border: Border.all(
          color: const Color(0xFF4E68B7).withOpacity(0.35),
          style: BorderStyle.solid,
          width: 1.5,
        ),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            children: [
              Container(
                padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 2),
                decoration: BoxDecoration(
                  color: const Color(0xFF4E68B7).withOpacity(0.1),
                  borderRadius: BorderRadius.circular(12),
                ),
                child: const Text(
                  'Conteúdo Profissional',
                  style: TextStyle(fontSize: 10, fontWeight: FontWeight.w600, color: Color(0xFF4E68B7)),
                ),
              ),
              const SizedBox(width: 6),
              Text(typeLabel, style: const TextStyle(fontSize: 11, color: Color(0xFF71717A))),
            ],
          ),
          const SizedBox(height: 8),
          Text(a.title, style: const TextStyle(fontSize: 15, fontWeight: FontWeight.w600, color: Color(0xFF172554))),
          const SizedBox(height: 4),
          Text(a.content, style: const TextStyle(fontSize: 13, color: Color(0xFF3F3F46))),
          if (a.externalUrl != null) ...[
            const SizedBox(height: 10),
            OutlinedButton(
              onPressed: _clicking ? null : _handleClick,
              style: OutlinedButton.styleFrom(
                side: const BorderSide(color: Color(0xFF4E68B7)),
                foregroundColor: const Color(0xFF4E68B7),
                padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 6),
                minimumSize: Size.zero,
                tapTargetSize: MaterialTapTargetSize.shrinkWrap,
                shape: const StadiumBorder(),
              ),
              child: Text(_clicking ? 'Abrindo...' : 'Saiba mais', style: const TextStyle(fontSize: 12)),
            ),
          ],
        ],
      ),
    );
  }
}
